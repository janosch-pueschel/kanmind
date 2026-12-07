from rest_framework import exceptions, serializers

from boards.models import Board


class PrimaryKeyRelatedFieldOr404(serializers.PrimaryKeyRelatedField):
    def __init__(self, **kwargs):
        self.not_found_message = kwargs.pop("not_found_message", None)
        super().__init__(**kwargs)

    def fail(self, key, **kwargs):
        if key == "does_not_exist":
            raise exceptions.NotFound(detail=self.not_found_message)

        super().fail(key, **kwargs)
