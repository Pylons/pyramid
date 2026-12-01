from webob import Response

from pyramid.httpexceptions import HTTPForbidden
from pyramid.util import bytes_


def x_view(request):  # pragma: no cover
    return Response('this is private!')


def forbidden_view(context, request):
    msg = context.message
    result = context.result
    message = msg + '\n' + str(result)
    resp = HTTPForbidden()
    resp.body = bytes_(message)
    return resp


def includeme(config):
    from tests.pkgs.aclsecuritypolicy import ACLSecurityPolicy

    config.set_security_policy(ACLSecurityPolicy())
    config.add_view(x_view, name='x', permission='private')
    config.add_view(forbidden_view, context=HTTPForbidden)
