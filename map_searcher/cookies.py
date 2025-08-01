from django.http import HttpResponse
def set_cookie(response, name, value, ex):
    response.set_cookie(key=name, value=value, max_age=ex)
    return response