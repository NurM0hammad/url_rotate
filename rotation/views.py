from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponseRedirect
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.paginator import Paginator
import json
from .models import URLGroup, URL
from .services import URLRotationService

def index(request):
    groups = URLGroup.objects.filter(is_active=True)
    return render(request, 'rotation/index.html', {'groups': groups})

def rotation_view(request, group_name):
    next_url_obj = URLRotationService.get_next_url(group_name, request)
    
    if next_url_obj:
        return HttpResponseRedirect(next_url_obj.url)
    else:
        return render(request, 'rotation/no_urls.html', {'group_name': group_name})

def api_get_next_url(request, group_name):
    next_url_obj = URLRotationService.get_next_url(group_name, request)
    
    if next_url_obj:
        return JsonResponse({
            'success': True,
            'url': next_url_obj.url,
            'title': next_url_obj.title,
            'group': group_name
        })
    else:
        return JsonResponse({
            'success': False,
            'error': 'No active URLs found in this group'
        }, status=404)

def api_get_stats(request, group_name):
    stats = URLRotationService.get_stats(group_name)
    
    if stats:
        return JsonResponse(stats)
    else:
        return JsonResponse({'error': 'Group not found'}, status=404)

def dashboard(request):
    groups = URLGroup.objects.prefetch_related('urls').all()
    return render(request, 'rotation/dashboard.html', {'groups': groups})

@csrf_exempt
@require_http_methods(["POST"])
def api_add_url(request):
    try:
        data = json.loads(request.body)
        group = get_object_or_404(URLGroup, name=data['group_name'])
        
        url = URL.objects.create(
            group=group,
            url=data['url'],
            title=data.get('title', ''),
            weight=data.get('weight', 1)
        )
        
        return JsonResponse({
            'success': True,
            'url': {
                'id': url.id,
                'url': url.url,
                'title': url.title,
                'weight': url.weight
            }
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)

@csrf_exempt
@require_http_methods(["POST"])
def api_update_url_status(request, url_id):
    try:
        url = get_object_or_404(URL, id=url_id)
        data = json.loads(request.body)
        url.is_active = data.get('is_active', url.is_active)
        url.save()
        
        return JsonResponse({'success': True})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)