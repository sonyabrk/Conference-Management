def navigation_context(request):
    user = request.user
    return {
        "is_manager": (
            user.is_authenticated and user.has_perm("talks.change_talk")
        ),
    }
