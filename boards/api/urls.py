from django.urls import path

from boards.api.views import (
    AssignedTaskListAPIView,
    BoardListCreateAPIView,
    BoardRetrieveUpdateDestroyAPIView,
    CommentDestroyAPIView,
    CommentListCreateAPIView,
    EmailRetrieveAPIView,
    ReviewingTaskListAPIView,
    TaskRetrieveUpdateDestroyAPIView,
)
from boards.api.views import (
    BoardListCreateAPIView,
    BoardRetrieveUpdateDestroyAPIView,
    TaskCreateAPIView,
)

urlpatterns = [
    path("boards/", BoardListCreateAPIView.as_view()),
    path("boards/<int:board_id>/", BoardRetrieveUpdateDestroyAPIView.as_view()),
    path("tasks/", TaskCreateAPIView.as_view()),
    path("tasks/assigned-to-me/", AssignedTaskListAPIView.as_view()),
    path("tasks/reviewing/", ReviewingTaskListAPIView.as_view()),
    path("tasks/<int:task_id>/", TaskRetrieveUpdateDestroyAPIView.as_view()),
    path("tasks/<int:task_id>/comments/", CommentListCreateAPIView.as_view()),
    path(
        "tasks/<int:task_id>/comments/<int:comment_id>/",
        CommentDestroyAPIView.as_view(),
    ),
    path("email-check/", EmailRetrieveAPIView.as_view()),
]
