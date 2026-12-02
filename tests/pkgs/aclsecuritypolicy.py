from pyramid.authorization import ACLHelper, Authenticated, Everyone


class ACLSecurityPolicy:
    """
    A minimal ACL-based security policy shared by the integration test apps.
    The user is identified by ``REMOTE_USER`` and permissions are checked
    against the context's ACL, as described in "Upgrading
    Authentication/Authorization" in "What's New in Pyramid 2.0".
    """

    def identity(self, request):
        return request.environ.get('REMOTE_USER')

    def authenticated_userid(self, request):
        return self.identity(request)

    def permits(self, request, context, permission):
        principals = [Everyone]
        userid = self.authenticated_userid(request)
        if userid is not None:
            principals += [Authenticated, userid]
        return ACLHelper().permits(context, principals, permission)

    def remember(self, request, userid, **kw):
        raise NotImplementedError()  # pragma: no cover

    def forget(self, request, **kw):
        raise NotImplementedError()  # pragma: no cover
