from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
import uuid
import secrets
import string
from datetime import timedelta

class Program(models.Model):
    """配布するプログラムの情報"""
    name = models.CharField(max_length=200, verbose_name="プログラム名")
    version = models.CharField(max_length=50, verbose_name="バージョン")
    file = models.FileField(upload_to="programs/", verbose_name="配布ファイル", blank=True, null=True)
    description = models.TextField(blank=True, verbose_name="説明")
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.name} v{self.version}"
    
    class Meta:
        verbose_name = "プログラム"
        verbose_name_plural = "プログラム"

class DownloadLink(models.Model):
    """ダウンロードリンクの情報"""
    program = models.ForeignKey(Program, on_delete=models.CASCADE, verbose_name="プログラム")
    token = models.CharField(max_length=100, unique=True, verbose_name="トークン")
    recipient = models.TextField(blank=True, verbose_name="受信者")
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="作成者")
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(verbose_name="有効期限")
    download_count = models.IntegerField(default=0, verbose_name="ダウンロード回数")
    is_active = models.BooleanField(default=True, verbose_name="有効")
    
    def save(self, *args, **kwargs):
        if not self.token:
            # ランダムな文字列を生成
            self.token = self.generate_random_token()
        if not self.expires_at:
            # 2日後に期限切れ
            self.expires_at = timezone.now() + timedelta(days=2)
        super().save(*args, **kwargs)
    
    @staticmethod
    def generate_random_token():
        """ランダムなトークンを生成"""
        # 英数字でランダムな20文字の文字列を生成
        characters = string.ascii_letters + string.digits
        return ''.join(secrets.choice(characters) for _ in range(20))
    
    def is_expired(self):
        """期限切れかどうかを判定"""
        return timezone.now() > self.expires_at
    
    def is_valid(self):
        """リンクが有効かどうかを判定"""
        return self.is_active and not self.is_expired()
    
    def get_download_url(self):
        """ダウンロードURLを取得"""
        return f"/download/{self.token}/"
    
    def __str__(self):
        return f"{self.program.name} - {self.recipient} ({self.token})"
    
    class Meta:
        verbose_name = "ダウンロードリンク"
        verbose_name_plural = "ダウンロードリンク"