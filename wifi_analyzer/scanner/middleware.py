class AdminSessionMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        is_admin_path = (
            request.path.startswith('/admin/') or
            request.path.startswith('/admin-login/') or
            request.path.startswith('/admindashboard/') or
            request.path.startswith('/admin-logout/') or
            request.path.startswith('/download-users/')
        )

        original_cookie = None
        cookie_swapped = False
        
        if is_admin_path:
            if 'admin_sessionid' in request.COOKIES:
                original_cookie = request.COOKIES.get('sessionid')
                request.COOKIES['sessionid'] = request.COOKIES['admin_sessionid']
                cookie_swapped = True
            else:
                original_cookie = request.COOKIES.pop('sessionid', None)
                cookie_swapped = True

        response = self.get_response(request)

        if is_admin_path:
            if 'sessionid' in response.cookies:
                morsel = response.cookies['sessionid']
                response.cookies['admin_sessionid'] = morsel.value
                new_morsel = response.cookies['admin_sessionid']
                for k, v in morsel.items():
                    if v:
                        new_morsel[k] = v
                del response.cookies['sessionid']

            # Clean up request.COOKIES changes
            if cookie_swapped:
                if original_cookie is not None:
                    request.COOKIES['sessionid'] = original_cookie
                elif 'sessionid' in request.COOKIES:
                    del request.COOKIES['sessionid']

        return response
