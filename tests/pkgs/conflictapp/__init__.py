from pyramid.response import Response
from tests.pkgs.aclsecuritypolicy import ACLSecurityPolicy


def aview(request):
    return Response('a view')


def routeview(request):
    return Response('route view')


def protectedview(request):
    return Response('protected view')


def includeme(config):
    # purposely sorta-randomly ordered (route comes after view naming it,
    # security policy comes after views)
    config.add_view(aview)
    config.add_view(protectedview, name='protected', permission='view')
    config.add_view(routeview, route_name='aroute')
    config.add_route('aroute', '/route')
    config.set_security_policy(ACLSecurityPolicy())
    config.include('tests.pkgs.conflictapp.included')
