import random
from django.utils import timezone
from .models import URLGroup, URL, RotationLog

class URLRotationService:
    
    @staticmethod
    def get_next_url(group_name, request=None):
        try:
            group = URLGroup.objects.get(name=group_name, is_active=True)
            active_urls = group.urls.filter(is_active=True)
            
            if not active_urls.exists():
                return None
            
            if group.rotation_type == 'sequential':
                next_url = URLRotationService._get_sequential_url(active_urls)
            elif group.rotation_type == 'random':
                next_url = URLRotationService._get_random_url(active_urls)
            elif group.rotation_type == 'weighted':
                next_url = URLRotationService._get_weighted_url(active_urls)
            else:
                next_url = active_urls.first()
            
            # Update URL stats
            if next_url:
                next_url.click_count += 1
                next_url.last_used = timezone.now()
                next_url.save()
                
                # Log the rotation
                RotationLog.objects.create(
                    url=next_url,
                    ip_address=URLRotationService._get_client_ip(request) if request else None,
                    user_agent=request.META.get('HTTP_USER_AGENT', '') if request else ''
                )
            
            return next_url
            
        except URLGroup.DoesNotExist:
            return None
    
    @staticmethod
    def _get_sequential_url(urls):
        # Get the least recently used URL
        return urls.order_by('last_used').first()
    
    @staticmethod
    def _get_random_url(urls):
        # Random selection
        return random.choice(list(urls))
    
    @staticmethod
    def _get_weighted_url(urls):
        # Weighted random selection
        weights = [url.weight for url in urls]
        return random.choices(list(urls), weights=weights, k=1)[0]
    
    @staticmethod
    def _get_client_ip(request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    @staticmethod
    def get_stats(group_name):
        try:
            group = URLGroup.objects.get(name=group_name)
            urls = group.urls.all()
            
            stats = {
                'group_name': group.name,
                'rotation_type': group.rotation_type,
                'total_urls': urls.count(),
                'active_urls': urls.filter(is_active=True).count(),
                'total_clicks': sum(url.click_count for url in urls),
                'urls': []
            }
            
            for url in urls:
                stats['urls'].append({
                    'id': url.id,
                    'url': url.url,
                    'title': url.title,
                    'click_count': url.click_count,
                    'weight': url.weight,
                    'is_active': url.is_active,
                    'last_used': url.last_used.strftime('%Y-%m-%d %H:%M:%S') if url.last_used else 'Never'
                })
            
            return stats
        except URLGroup.DoesNotExist:
            return None