class RootFactory:
    __acl__ = [('Allow', 'fred', 'view')]

    def __init__(self, request):
        pass


class LocalRootFactory:
    __acl__ = [('Allow', 'bob', 'view')]

    def __init__(self, request):
        pass


def includeme(config):
    from tests.pkgs.aclsecuritypolicy import ACLSecurityPolicy

    config.set_security_policy(ACLSecurityPolicy())
    config.add_static_view('allowed', 'tests:fixtures/static/')
    config.add_static_view(
        'protected', 'tests:fixtures/static/', permission='view'
    )
    config.add_static_view(
        'factory_protected',
        'tests:fixtures/static/',
        permission='view',
        factory=LocalRootFactory,
    )
