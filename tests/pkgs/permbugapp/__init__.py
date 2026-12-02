from html import escape

from pyramid.response import Response
from pyramid.security import view_execution_permitted


def x_view(request):  # pragma: no cover
    return Response('this is private!')


def test(context, request):
    # should return false
    msg = 'Allow ./x? %s' % repr(
        view_execution_permitted(context, request, 'x')
    )
    return Response(escape(msg))


def includeme(config):
    from tests.pkgs.aclsecuritypolicy import ACLSecurityPolicy

    config.set_security_policy(ACLSecurityPolicy())
    config.add_view(test, name='test')
    config.add_view(x_view, name='x', permission='private')
