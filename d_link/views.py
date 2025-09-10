from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse, Http404, FileResponse
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.conf import settings
from .models import Program, DownloadLink
from .forms import DownloadLinkForm
import os
import mimetypes

@login_required
def admin_panel(request):
    """管理者パネル - ダウンロードリンク生成"""
    if request.method == 'POST':
        form = DownloadLinkForm(request.POST)
        if form.is_valid():
            download_link = form.save(commit=False)
            download_link.created_by = request.user
            download_link.save()
            
            page_url = request.build_absolute_uri(f"/page/{download_link.token}/")
            file_url = request.build_absolute_uri(f"/download/{download_link.token}/")
            messages.success(
                request,
                f'''
                ダウンロードページのリンクが生成されました: 
                <span id="page-link">{page_url}</span>
                <button class="btn btn-sm btn-outline-primary copy-btn" data-copy="{page_url}">
                    コピー
                </button>
                <br>
                直接ダウンロードリンク: 
                <span id="file-link">{file_url}</span>
                <button class="btn btn-sm btn-outline-primary copy-btn" data-copy="{file_url}">
                    コピー
                </button>
                '''
            )
            return redirect('admin_panel')
    else:
        form = DownloadLinkForm()
    
    # 最近作成されたリンクを表示
    recent_links = DownloadLink.objects.filter(
        created_by=request.user
    ).order_by('-created_at')[:10]
    
    context = {
        'form': form,
        'recent_links': recent_links,
    }
    return render(request, 'd_link/admin_panel.html', context)


def download_file(request, token):
    download_link = get_object_or_404(DownloadLink, token=token)

    if not download_link.is_valid():
        return render(request, 'd_link/download_page.html', {
            'error': 'このダウンロードリンクは無効または期限切れです。',
            'download_link': download_link
        })

    program_file = download_link.program.file
    if not program_file:
        return render(request, 'd_link/download_page.html', {
            'error': 'ファイルが設定されていません。',
            'download_link': download_link
        })

    file_path = program_file.path  # FileFieldなら絶対パスを取得できる

    if not os.path.exists(file_path):
        return render(request, 'd_link/download_page.html', {
            'error': 'ファイルが見つかりません。',
            'download_link': download_link
        })

    download_link.download_count += 1
    download_link.save()

    try:
        response = FileResponse(
            open(file_path, 'rb'),
            as_attachment=True,
            filename=os.path.basename(file_path)
        )
        content_type, _ = mimetypes.guess_type(file_path)
        if content_type:
            response['Content-Type'] = content_type
        return response
    except Exception as e:
        return render(request, 'd_link/download_page.html', {
            'error': f'ファイルのダウンロード中にエラーが発生しました: {str(e)}',
            'download_link': download_link
        })


def download_page(request, token):
    """ダウンロードページ"""
    download_link = get_object_or_404(DownloadLink, token=token)
    
    context = {
        'download_link': download_link,
        'is_valid': download_link.is_valid(),
    }
    return render(request, 'd_link/download_page.html', context)