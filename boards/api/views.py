from django.db.models import Q
from rest_framework.exceptions import PermissionDenied
from rest_framework.generics import (
    CreateAPIView,
    ListAPIView,
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView,
)
from rest_framework.permissions import IsAuthenticated

from boards.api.permissions import (
    IsBoardMember,
    IsBoardMemberOrOwner,
    IsBoardOwner,
    IsTaskAuthor,
)
from boards.api.serializers import (
    BoardDetailSerializer,
    BoardSerializer,
    BoardUpdateSerializer,
    TaskSerializer,
    TaskUpdateSerializer,
)
from boards.models import Board, Task


class BoardListCreateAPIView(ListCreateAPIView):
    queryset = Board.objects.all()
    serializer_class = BoardSerializer

    def filter_queryset(self, queryset):
        print(self.request.user.id)
        return queryset.filter(
            Q(owner_id=self.request.user) | Q(members__id=self.request.user.id)
        ).distinct()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class BoardRetrieveUpdateDestroyAPIView(RetrieveUpdateDestroyAPIView):
    lookup_url_kwarg = "board_id"
    queryset = Board.objects.all()

    def get_serializer_class(self):
        if self.request.method == "PATCH":
            return BoardUpdateSerializer

        return BoardDetailSerializer

    def get_permissions(self):
        if self.request.method == "DELETE":
            return [IsAuthenticated(), IsBoardOwner()]

        return [IsAuthenticated(), IsBoardMemberOrOwner()]


class TaskCreateAPIView(CreateAPIView):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer

    def perform_create(self, serializer):
        board_members = serializer.validated_data["board"].members.all()
        user = self.request.user

        if not user in board_members:
            raise PermissionDenied

        serializer.save(author=self.request.user)


class AssignedTaskListAPIView(ListAPIView):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer

    def filter_queryset(self, queryset):
        return queryset.filter(assignee=self.request.user)


class ReviewingTaskListAPIView(ListAPIView):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer

    def filter_queryset(self, queryset):
        return queryset.filter(reviewer=self.request.user)


class TaskRetrieveUpdateDestroyAPIView(RetrieveUpdateDestroyAPIView):
    lookup_url_kwarg = "task_id"
    queryset = Task.objects.all()
    serializer_class = TaskUpdateSerializer

    def get_permissions(self):
        if self.request.method == "PATCH":
            return [IsAuthenticated(), IsBoardMember()]

        if self.request.method == "DELETE":
            return [IsAuthenticated(), (IsBoardMember | IsTaskAuthor)()]
