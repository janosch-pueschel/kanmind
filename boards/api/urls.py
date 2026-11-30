from django.urls import path

from boards.api.views import BoardListCreateAPIView

urlpatterns = [path("boards/", BoardListCreateAPIView.as_view())]
