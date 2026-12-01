from rest_framework import permissions


class IsBoardMemberOrOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        is_owner = obj.owner_id == request.user.id
        is_member = obj.members.filter(id=request.user.id).exists()
        return is_owner or is_member


class IsBoardOwner(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return obj.owner_id == request.user.id


class IsBoardMember(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        is_member = obj.board.members.filter(id=request.user.id).exists()
        return is_member


class IsTaskAuthor(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        is_author = obj.author == request.user
        return is_author
