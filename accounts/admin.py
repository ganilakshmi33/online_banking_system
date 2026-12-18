from django.contrib import admin
from django.contrib.auth.models import User
from django.contrib.auth.admin import UserAdmin

# Register your models here.

from django.contrib import admin
from .models import BankAccount, Transaction, TransferOTP


@admin.register(BankAccount)
class BankAccountAdmin(admin.ModelAdmin):
    list_display = (
        "account_number",
        "user",
        "balance",
        "created_at",
    )
    search_fields = (
        "account_number",
        "user__username",
        "user__email",
    )
    readonly_fields = ("account_number", "created_at")
    ordering = ("-created_at",)


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "account",
        "transaction_type",
        "amount",
        "created_at",
    )
    search_fields = (
        "account__account_number",
        "account__user__username",
    )
    list_filter = ("transaction_type", "created_at")
    readonly_fields = (
        "account",
        "transaction_type",
        "amount",
        "description",
        "created_at",
    )
    ordering = ("-created_at",)


@admin.register(TransferOTP)
class TransferOTPAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "recipient_account",
        "amount",
        "attempts",
        "created_at",
        "is_verified",
    )
    search_fields = (
        "user__username",
        "recipient_account__account_number",
    )
    readonly_fields = (
        "user",
        "recipient_account",
        "amount",
        "otp",
        "attempts",
        "created_at",
        "is_verified",
    )
    ordering = ("-created_at",)
admin.site.unregister(User)
admin.site.register(User, UserAdmin)