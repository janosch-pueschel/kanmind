from django.urls import path

from boards.api.views import BoardListCreateAPIView, BoardRetrieveUpdateDestroyAPIView

urlpatterns = [
    path("boards/", BoardListCreateAPIView.as_view()),
    path("boards/<int:board_id>", BoardRetrieveUpdateDestroyAPIView.as_view()),
]
