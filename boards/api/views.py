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
            return [IsAuthenticated(), (IsBoardMember | IsAuthor)()]


class CommentListCreateAPIView(ListCreateAPIView):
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
    lookup_url_kwarg = "comment_id"
    queryset = Comment.objects.all()
    permission_classes = [IsAuthenticated, IsAuthor]


class EmailRetrieveAPIView(RetrieveAPIView):
    queryset = CustomUser.objects.all()
    serializer_class = EmailSerializer

    def get_object(self):
        email = self.request.query_params.get("email")

        if not email:
            raise ValidationError({"email": "This query parameter is required."})

        queryset = get_object_or_404(self.queryset.filter(email=email))

        return queryset
