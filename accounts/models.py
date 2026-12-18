from django.db import models

# Create your models here.

from django.db import models
from django.contrib.auth.models import User
import secrets


class BankAccount(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="bank_account"
    )

    account_number = models.CharField(
        max_length=12,
        unique=True,
        blank=True
    )

    balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0.00
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.account_number:
            while True:
                number = str(secrets.randbelow(900000000000) + 100000000000)

                if not BankAccount.objects.filter(account_number=number).exists():
                    self.account_number = number
                    break

        super().save(*args, **kwargs)

    def __str__(self):
        return self.account_number

class Transaction(models.Model):

    TRANSACTION_TYPES = [
        ("DEPOSIT", "Deposit"),
        ("WITHDRAWAL", "Withdrawal"),
        ("TRANSFER", "Transfer"),
    ]

    account = models.ForeignKey(
        BankAccount,
        on_delete=models.CASCADE,
        related_name="transactions"
    )

    transaction_type = models.CharField(
        max_length=20,
        choices=TRANSACTION_TYPES
    )

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    description = models.CharField(
        max_length=255,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.transaction_type} - {self.amount}"
class TransferOTP(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    recipient_account = models.ForeignKey(
        BankAccount,
        on_delete=models.CASCADE,
        related_name="received_otps"
    )

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    otp = models.CharField(max_length=128)
    attempts = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return f"OTP for {self.user.username}"
    recipient_account = models.ForeignKey(
        BankAccount,
        on_delete=models.CASCADE,
        related_name="received_otps"
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )
    otp = models.CharField(max_length=128)
    attempts = models.PositiveSmallIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    is_verified = models.BooleanField(default=False)

    def __str__(self):
        return f"OTP for {self.user.username}"