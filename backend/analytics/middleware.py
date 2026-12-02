from .models import Visit

class AnalyticsMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # 记录访问信息
        if not request.path.startswith('/admin/') and not request.path.startswith('/static/') and not request.path.startswith('/media/'):
            Visit.objects.create(
                ip_address=request.META.get('REMOTE_ADDR', ''),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                path=request.path,
                referer=request.META.get('HTTP_REFERER', '')
            )
        
        response = self.get_response(request)
        return response
