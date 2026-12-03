from rest_framework import permissions

from boards.models import Task


class IsBoardMemberOrOwner(permissions.BasePermission):
    """Allow access to a board's owner or members."""

    def has_object_permission(self, request, view, obj):
        is_owner = obj.owner_id == request.user.id
        is_member = obj.members.filter(id=request.user.id).exists()
        return is_owner or is_member


class IsBoardOwner(permissions.BasePermission):
    """Allow access only to the owner of the board. Currently only supports an object which is either an instance of Board or Task."""

    def has_object_permission(self, request, view, obj):
        if isinstance(obj, Task):
            return obj.board.owner_id == request.user.id

        return obj.owner_id == request.user.id


class IsBoardMember(permissions.BasePermission):
    """Allow access only to members of the board. Currently only supports an object which is an instance of Task."""

    def has_object_permission(self, request, view, obj):
        is_member = obj.board.members.filter(id=request.user.id).exists()
        return is_member


class IsAuthor(permissions.BasePermission):
    """Allow access only to the author of the object."""

    def has_object_permission(self, request, view, obj):
        is_author = obj.author == request.user
        return is_author
