
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.forms import AuthenticationForm
from django.db import transaction
from django.contrib.auth import login, logout
from django.contrib.auth.hashers import make_password, check_password
from django.contrib.auth.forms import PasswordChangeForm
import secrets
from datetime import timedelta

from django.core.mail import send_mail
from django.utils import timezone

from .forms import RegistrationForm, DepositForm, WithdrawForm, TransferForm, ProfileUpdateForm
from .models import BankAccount, Transaction, TransferOTP


def register(request):
    if request.method == "POST":
        form = RegistrationForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Registration successful! Please login.")
            return redirect("login")
    else:
        form = RegistrationForm()

    return render(request, "accounts/register.html", {"form": form})


def user_login(request):
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect("dashboard")
    else:
        form = AuthenticationForm()

    return render(request, "accounts/login.html", {"form": form})


@login_required(login_url="login")
def dashboard(request):

    account, created = BankAccount.objects.get_or_create(
        user=request.user
    )

    transactions = account.transactions.order_by("-created_at")

    transaction_count = transactions.count()

    return render(
    request,
    "accounts/dashboard.html",
    {
        "account": account,
        "transactions": transactions,
        "transaction_count": transaction_count
    }
)

@login_required(login_url="login")
def deposit(request):

    account = get_object_or_404(
        BankAccount,
        user=request.user
    )

    if request.method == "POST":
        form = DepositForm(request.POST)

        if form.is_valid():
            amount = form.cleaned_data["amount"]

            with transaction.atomic():
                account = BankAccount.objects.select_for_update().get(
                    pk=account.pk
                )

                account.balance += amount
                account.save(update_fields=["balance"])

                Transaction.objects.create(
                    account=account,
                    transaction_type="DEPOSIT",
                    amount=amount,
                    description="Money deposited"
                )

            messages.success(request, "Deposit successful!")
            return redirect("dashboard")
    else:
        form = DepositForm()

    return render(
        request,
        "accounts/deposit.html",
        {"form": form}
    )
@login_required(login_url="login")
def withdraw(request):

    account = get_object_or_404(
        BankAccount,
        user=request.user
    )

    if request.method == "POST":
        form = WithdrawForm(request.POST)

        if form.is_valid():
            amount = form.cleaned_data["amount"]

            with transaction.atomic():
                account = BankAccount.objects.select_for_update().get(
                    pk=account.pk
                )

                if account.balance >= amount:
                    account.balance -= amount
                    account.save(update_fields=["balance"])

                    Transaction.objects.create(
                        account=account,
                        transaction_type="WITHDRAWAL",
                        amount=amount,
                        description="Money withdrawn"
                    )

                    messages.success(request, "Withdrawal successful!")
                    return redirect("dashboard")

                else:
                    messages.error(request, "Insufficient balance!")

    else:
        form = WithdrawForm()

    return render(
        request,
        "accounts/withdraw.html",
        {"form": form}
    )
def user_logout(request):
    if request.method == "POST":
        logout(request)
        return redirect("login")

    return redirect("dashboard")
@login_required(login_url="login")
def transfer(request):
    sender_account = get_object_or_404(
        BankAccount,
        user=request.user
    )

    if request.method == "POST":
        form = TransferForm(request.POST)

        if form.is_valid():
            recipient_number = form.cleaned_data["recipient_account_number"]
            amount = form.cleaned_data["amount"]

            recipient = BankAccount.objects.filter(
                account_number=recipient_number
            ).first()

            if recipient is None:
                messages.error(request, "Recipient account not found!")

            elif recipient.pk == sender_account.pk:
                messages.error(request, "You cannot transfer money to your own account!")

            else:
                with transaction.atomic():
                    account_ids = sorted([sender_account.pk, recipient.pk])

                    locked_accounts = list(
                        BankAccount.objects.select_for_update()
                        .filter(pk__in=account_ids)
                        .order_by("pk")
                    )

                    accounts = {acc.pk: acc for acc in locked_accounts}

                    sender = accounts[sender_account.pk]
                    receiver = accounts[recipient.pk]

                    if sender.balance >= amount:
                        sender.balance -= amount
                        receiver.balance += amount

                        sender.save(update_fields=["balance"])
                        receiver.save(update_fields=["balance"])

                        Transaction.objects.create(
                            account=sender,
                            transaction_type="TRANSFER",
                            amount=amount,
                            description=f"Transferred to {receiver.account_number}"
                        )

                        Transaction.objects.create(
                            account=receiver,
                            transaction_type="TRANSFER",
                            amount=amount,
                            description=f"Received from {sender.account_number}"
                        )

                        messages.success(request, "Money transferred successfully!")
                        return redirect("dashboard")

                    else:
                        messages.error(request, "Insufficient balance!")

    else:
        form = TransferForm()

    return render(
        request,
        "accounts/transfer.html",
        {"form": form}
    )

@login_required(login_url="login")

@login_required(login_url="login")
def verify_transfer_otp(request):
    otp_id = request.session.get("pending_transfer_otp_id")

    if not otp_id:
        messages.error(request, "No pending transfer found.")
        return redirect("transfer")

    otp_record = TransferOTP.objects.filter(
        id=otp_id,
        user=request.user,
        is_verified=False
    ).first()

    if not otp_record:
        request.session.pop("pending_transfer_otp_id", None)
        messages.error(request, "Invalid or expired transfer request.")
        return redirect("transfer")

    if timezone.now() > otp_record.created_at + timedelta(minutes=5):
        otp_record.delete()
        request.session.pop("pending_transfer_otp_id", None)
        messages.error(request, "OTP expired. Please start the transfer again.")
        return redirect("transfer")

    if otp_record.attempts >= 5:
        otp_record.delete()
        request.session.pop("pending_transfer_otp_id", None)
        messages.error(request, "Maximum OTP attempts exceeded.")
        return redirect("transfer")

    if request.method == "POST":
        entered_otp = request.POST.get("otp", "").strip()

        if not check_password(entered_otp, otp_record.otp):
            otp_record.attempts += 1
            otp_record.save(update_fields=["attempts"])

            if otp_record.attempts >= 5:
                otp_record.delete()
                request.session.pop("pending_transfer_otp_id", None)
                messages.error(request, "Maximum OTP attempts exceeded.")
                return redirect("transfer")

            messages.error(request, "Incorrect OTP. Please try again.")

        else:
            with transaction.atomic():
                accounts = list(
                    BankAccount.objects.select_for_update()
                    .filter(
                        pk__in=[
                            request.user.bank_account.pk,
                            otp_record.recipient_account_id
                        ]
                    )
                    .order_by("pk")
                )

                account_map = {acc.pk: acc for acc in accounts}
                sender = account_map.get(request.user.bank_account.pk)
                receiver = account_map.get(otp_record.recipient_account_id)

                if sender is None or receiver is None:
                    messages.error(request, "Bank account not found.")
                    return redirect("transfer")

                if sender.balance < otp_record.amount:
                    messages.error(request, "Insufficient balance!")
                    return redirect("transfer")

                amount = otp_record.amount

                sender.balance -= amount
                receiver.balance += amount

                sender.save(update_fields=["balance"])
                receiver.save(update_fields=["balance"])

                Transaction.objects.create(
                    account=sender,
                    transaction_type="TRANSFER",
                    amount=amount,
                    description=f"Transferred to {receiver.account_number}"
                )

                Transaction.objects.create(
                    account=receiver,
                    transaction_type="TRANSFER",
                    amount=amount,
                    description=f"Received from {sender.account_number}"
                )

                otp_record.delete()

            request.session.pop("pending_transfer_otp_id", None)
            messages.success(request, "OTP verified. Money transferred successfully!")
            return redirect("dashboard")

    return render(
        request,
        "accounts/verify_transfer_otp.html"
    )

@login_required(login_url="login")
def profile(request):
    account = get_object_or_404(
        BankAccount,
        user=request.user
    )

    if request.method == "POST":
        form = ProfileUpdateForm(
            request.POST,
            instance=request.user
        )

        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect("profile")
    else:
        form = ProfileUpdateForm(instance=request.user)

    return render(
        request,
        "accounts/profile.html",
        {
            "account": account,
            "form": form
        }
    )

@login_required(login_url="login")
def transfer(request):
    sender_account = get_object_or_404(
        BankAccount,
        user=request.user
    )

    if request.method == "POST":
        form = TransferForm(request.POST)

        if form.is_valid():
            recipient_number = form.cleaned_data["recipient_account_number"]
            amount = form.cleaned_data["amount"]

            recipient = BankAccount.objects.filter(
                account_number=recipient_number
            ).first()

            if recipient is None:
                messages.error(request, "Recipient account not found!")

            elif recipient.pk == sender_account.pk:
                messages.error(request, "You cannot transfer money to your own account!")

            elif sender_account.balance < amount:
                messages.error(request, "Insufficient balance!")

            elif amount > 10000:
                otp_code = f"{secrets.randbelow(1000000):06d}"

                TransferOTP.objects.filter(
                    user=request.user,
                    is_verified=False
                ).delete()

                otp_record = TransferOTP.objects.create(
                    user=request.user,
                    recipient_account=recipient,
                    amount=amount,
                    otp=make_password(otp_code)
                )

                send_mail(
                    subject="Online Banking Transfer OTP",
                    message=(
                        f"Your OTP is {otp_code}. "
                        "It is valid for 5 minutes. "
                        "Do not share this OTP with anyone."
                    ),
                    from_email=None,
                    recipient_list=[request.user.email],
                    fail_silently=False
                )

                request.session["pending_transfer_otp_id"] = otp_record.id

                messages.success(
                    request,
                    "OTP sent successfully. Please verify your transfer."
                )

                return redirect("verify_transfer_otp")

            else:
                with transaction.atomic():
                    accounts = list(
                        BankAccount.objects.select_for_update()
                        .filter(pk__in=[sender_account.pk, recipient.pk])
                        .order_by("pk")
                    )

                    account_map = {acc.pk: acc for acc in accounts}
                    sender = account_map[sender_account.pk]
                    receiver = account_map[recipient.pk]

                    if sender.balance < amount:
                        messages.error(request, "Insufficient balance!")
                        return redirect("transfer")

                    sender.balance -= amount
                    receiver.balance += amount

                    sender.save(update_fields=["balance"])
                    receiver.save(update_fields=["balance"])

                    Transaction.objects.create(
                        account=sender,
                        transaction_type="TRANSFER",
                        amount=amount,
                        description=f"Transferred to {receiver.account_number}"
                    )

                    Transaction.objects.create(
                        account=receiver,
                        transaction_type="TRANSFER",
                        amount=amount,
                        description=f"Received from {sender.account_number}"
                    )

                messages.success(request, "Money transferred successfully!")
                return redirect("dashboard")

    else:
        form = TransferForm()

    return render(
        request,
        "accounts/transfer.html",
        {"form": form}
    )
@login_required(login_url="login")
def change_password(request):

    if request.method == "POST":
        form = PasswordChangeForm(
            user=request.user,
            data=request.POST
        )

        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)

            messages.success(
                request,
                "Password changed successfully!"
            )
            return redirect("profile")

    else:
        form = PasswordChangeForm(user=request.user)

    return render(
        request,
        "accounts/change_password.html",
        {"form": form}
    )
