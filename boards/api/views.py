from django.db.models import Q
from rest_framework.generics import ListCreateAPIView

from boards.api.serializers import BoardSerializer
from boards.models import Board


class BoardListCreateAPIView(ListCreateAPIView):
    queryset = Board.objects.all()
    serializer_class = BoardSerializer

    def filter_queryset(self, queryset):
        print(self.request.user.id)
        return queryset.filter(
            Q(owner_id=self.request.user) | Q(members__id=self.request.user.id)
        )

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


#
