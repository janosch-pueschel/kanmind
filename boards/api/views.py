from django.db.models import Q
from rest_framework.generics import (
    CreateAPIView,
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView,
)
from rest_framework.permissions import IsAuthenticated

from boards.api.permissions import IsBoardMemberOrOwner, IsBoardOwner
from boards.api.serializers import (
    BoardDetailSerializer,
    BoardSerializer,
    BoardUpdateSerializer,
    TaskSerializer,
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
