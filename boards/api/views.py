from django.db.models import Q
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.generics import (
    CreateAPIView,
    DestroyAPIView,
    ListAPIView,
    ListCreateAPIView,
    RetrieveAPIView,
    RetrieveUpdateDestroyAPIView,
    get_object_or_404,
)
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from boards.api.permissions import (
    IsBoardMember,
    IsBoardMemberOrOwner,
    IsBoardOwner,
    IsAuthor,
)
from boards.api.serializers import (
    BoardDetailSerializer,
    BoardSerializer,
    BoardUpdateSerializer,
    CommentSerializer,
    EmailSerializer,
    TaskSerializer,
    TaskUpdateSerializer,
)
from boards.models import Board, Comment, Task
from user_auth.models import CustomUser


class BoardListCreateAPIView(ListCreateAPIView):
    """List boards available to the user or create a board they own."""

    queryset = Board.objects.all()
    serializer_class = BoardSerializer

    def get_queryset(self):
        return self.queryset.filter(
            Q(owner_id=self.request.user) | Q(members__id=self.request.user.id)
        ).distinct()

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class BoardRetrieveUpdateDestroyAPIView(RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a board with owner/member access checks."""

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
    """Create a task on a board the requesting user belongs to."""

    queryset = Task.objects.all()
    serializer_class = TaskSerializer

    def perform_create(self, serializer):
        board_members = serializer.validated_data["board"].members.all()
        user = self.request.user

        if not user in board_members:
            raise PermissionDenied

        serializer.save(author=self.request.user)


class AssignedTaskListAPIView(ListAPIView):
    """List tasks assigned to the requesting user."""

    queryset = Task.objects.all()
    serializer_class = TaskSerializer

    def get_queryset(self):
        return self.queryset.filter(assignee=self.request.user)


class ReviewingTaskListAPIView(ListAPIView):
    """List tasks awaiting review by the requesting user."""

    queryset = Task.objects.all()
    serializer_class = TaskSerializer

    def get_queryset(self):
        return self.queryset.filter(reviewer=self.request.user)


class TaskRetrieveUpdateDestroyAPIView(RetrieveUpdateDestroyAPIView):
    """Retrieve, update, or delete a task with board-based access checks."""

    lookup_url_kwarg = "task_id"
    http_method_names = ["patch", "delete", "options"]
    queryset = Task.objects.all()
    serializer_class = TaskUpdateSerializer

    def get_permissions(self):
        if self.request.method == "PATCH":
            return [IsAuthenticated(), IsBoardMember()]

        if self.request.method == "DELETE":
            return [IsAuthenticated(), (IsBoardOwner | IsAuthor)()]

        return [IsAuthenticated()]


class CommentListCreateAPIView(ListCreateAPIView):
    """List or create comments on a task accessible to the requesting user."""

    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated, IsBoardMember]

    def get_queryset(self):
        task = self.get_task()
        return self.queryset.filter(task=task)

    def perform_create(self, serializer):
        task = self.get_task()
        serializer.save(task=task, author=self.request.user)

    def get_task(self):
        task = get_object_or_404(Task, pk=self.kwargs["task_id"])
        self.check_object_permissions(self.request, task)
        return task


class CommentDestroyAPIView(DestroyAPIView):
    """Delete a comment authored by the requesting user."""

    lookup_url_kwarg = "comment_id"
    queryset = Comment.objects.all()
    permission_classes = [IsAuthenticated, IsAuthor]

    def perform_destroy(self, instance):
        task_id = self.kwargs["task_id"]
        task = get_object_or_404(Task, pk=task_id)

        if task:
            super().perform_destroy(instance)


class EmailRetrieveAPIView(RetrieveAPIView):
    """Retrieve a user's public details by email address."""

    queryset = CustomUser.objects.all()
    serializer_class = EmailSerializer

    def get_object(self):
        serializer = self.get_serializer(data=self.request.query_params)
        serializer.is_valid(raise_exception=True)

        user = get_object_or_404(
            self.get_queryset(), email=serializer.validated_data["email"]
        )

        return user
