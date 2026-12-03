from pyramid.httpexceptions import HTTPBadRequest, HTTPForbidden, HTTPNotFound

NotFound = HTTPNotFound  # bw compat
Forbidden = HTTPForbidden  # bw compat


class BadCSRFOrigin(HTTPBadRequest):
    """
    This exception indicates the request has failed cross-site request forgery
    origin validation.
    """

    explanation = (
        "Bad CSRF Origin. Access is denied. This server can not verify that "
        "the origin or referrer of your request matches the current site. "
        "Either your browser supplied the wrong Origin or Referrer or it did "
        "not supply one at all."
    )


class BadCSRFToken(HTTPBadRequest):
    """
    This exception indicates the request has failed cross-site request
    forgery token validation.
    """

    explanation = (
        'Bad CSRF token received. Access is denied. This server can not '
        'verify that your cross-site request forgery token belongs to your '
        'login session. Either you supplied the wrong cross-site request '
        'forgery token or your session no longer exists. This may be due to '
        'session timeout or because browser is not supplying the credentials '
        'required, as can happen when the browser has cookies turned off.'
    )


class PredicateMismatch(HTTPNotFound):
    """
    This exception is raised by multiviews when no view matches
    all given predicates.

    This exception subclasses the
    :class:`~pyramid.httpexceptions.HTTPNotFound` exception for a specific
    reason: if it reaches the main exception handler, it should be treated
    as :class:`~pyramid.httpexceptions.HTTPNotFound` by any exception view
    registrations. Thus, typically, this exception will not be seen
    publicly.

    However, this exception will be raised if the predicates of all
    views configured to handle another exception context cannot be
    successfully matched.  For instance, if a view is configured to
    handle a context of ``HTTPForbidden`` and the configured with
    additional predicates, then :class:`PredicateMismatch` will be
    raised if:

    * An original view callable has raised
      :class:`~pyramid.httpexceptions.HTTPForbidden` (thus invoking an
      exception view); and
    * The given request fails to match all predicates for said
      exception view associated with
      :class:`~pyramid.httpexceptions.HTTPForbidden`.

    The same applies to any type of exception being handled by an
    exception view.
    """


class URLDecodeError(UnicodeDecodeError):
    """
    This exception is raised when :app:`Pyramid` cannot
    successfully decode a URL or a URL path segment.  This exception
    behaves just like the Python builtin
    :exc:`UnicodeDecodeError`. It is a subclass of the builtin
    :exc:`UnicodeDecodeError` exception only for identity purposes,
    mostly so an exception view can be registered when a URL cannot be
    decoded.
    """


class ConfigurationError(Exception):
    """Raised when inappropriate input values are supplied to an API
    method of a :term:`Configurator`.

    Some subclasses, such as :class:`MissingSessionFactoryError`, are raised
    at runtime when an application uses a feature it never configured.
    """


class MissingSessionFactoryError(ConfigurationError, AttributeError):
    """Raised by :attr:`pyramid.request.Request.session`, and by the default
    :term:`CSRF storage policy`, when no :term:`session factory` has been
    registered.

    It is also an :exc:`AttributeError`, so ``hasattr(request, 'session')``
    and ``getattr(request, 'session', None)`` keep returning a false value.

    .. versionadded:: 2.2

    """


class MissingRouteError(ConfigurationError, KeyError):
    """Raised when generating a URL for a :term:`route` name that has not
    been added with :meth:`pyramid.config.Configurator.add_route`, for
    example by :meth:`pyramid.request.Request.route_url`.

    The requested name is available as ``route_name``.  It is also a
    :exc:`KeyError`.

    .. versionadded:: 2.2

    """

    def __init__(self, route_name):
        self.route_name = route_name
        super().__init__(f'No such route named {route_name}')

    def __reduce__(self):
        return (self.__class__, (self.route_name,))


class MissingStaticViewError(ConfigurationError, ValueError):
    """Raised when generating a URL for an :term:`asset specification` that
    no static view serves, for example by
    :meth:`pyramid.request.Request.static_url`.  Register one with
    :meth:`pyramid.config.Configurator.add_static_view`.

    The requested asset specification or path is available as ``path``.  It
    is also a :exc:`ValueError`.

    .. versionadded:: 2.2

    """

    def __init__(self, path):
        self.path = path
        super().__init__(f'No static URL definition matching {path}')

    def __reduce__(self):
        return (self.__class__, (self.path,))


class MissingRendererFactoryError(ConfigurationError, ValueError):
    """Raised when a :term:`renderer` is requested whose name or file
    extension has no registered :term:`renderer factory`, for example
    rendering ``index.jinja2`` before including ``pyramid_jinja2``.

    The requested renderer type, such as ``'.jinja2'`` or ``'json'``, is
    available as ``renderer_type``.  It is also a :exc:`ValueError`.

    .. versionadded:: 2.2

    """

    def __init__(self, renderer_type):
        self.renderer_type = renderer_type
        super().__init__(f'No such renderer factory {renderer_type}')

    def __reduce__(self):
        return (self.__class__, (self.renderer_type,))


class ConfigurationConflictError(ConfigurationError):
    """Raised when a configuration conflict is detected during action
    processing"""

    def __init__(self, conflicts):
        self._conflicts = conflicts

    def __str__(self):
        r = ["Conflicting configuration actions"]
        for discriminator, infos in self._conflicts.items():
            r.append(f"  For: {discriminator}")
            for info in infos:
                for line in str(info).rstrip().split('\n'):
                    r.append("    " + line)

        return '\n'.join(r)


class ConfigurationExecutionError(ConfigurationError):
    """An error occurred during execution of a configuration action"""

    def __init__(self, etype, evalue, info):
        self.etype, self.evalue, self.info = etype, evalue, info

    def __str__(self):
        return f"{self.etype}: {self.evalue}\n  in:\n  {self.info}"


class CyclicDependencyError(Exception):
    """The exception raised when the Pyramid topological sorter detects a
    cyclic dependency."""

    def __init__(self, cycles):
        self.cycles = cycles

    def __str__(self):
        L = []
        cycles = self.cycles
        for cycle in cycles:
            dependent = cycle
            dependees = cycles[cycle]
            L.append(f'{dependent!r} sorts before {dependees!r}')
        msg = 'Implicit ordering cycle:' + '; '.join(L)
        return msg
