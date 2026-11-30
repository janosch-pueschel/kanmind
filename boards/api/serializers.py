from rest_framework import serializers

from boards.models import Board, Task
from user_auth.models import CustomUser


class BoardSerializer(serializers.ModelSerializer):
    member_count = serializers.SerializerMethodField(read_only=True)
    ticket_count = serializers.SerializerMethodField(read_only=True)
    tasks_to_do_count = serializers.SerializerMethodField(read_only=True)
    tasks_high_prio_count = serializers.SerializerMethodField(read_only=True)
    members = serializers.PrimaryKeyRelatedField(
        many=True, queryset=CustomUser.objects.all(), write_only=True
    )

    class Meta:
        model = Board
        fields = [
            "id",
            "title",
            "member_count",
            "ticket_count",
            "tasks_to_do_count",
            "tasks_high_prio_count",
            "owner_id",
            "members",
        ]
        read_only_fields = [
            "id",
            "owner_id",
        ]

    def get_member_count(self, obj):
        return obj.members.count()

    def get_ticket_count(self, obj):
        return Task.objects.filter(board=obj.id).count()

    def get_tasks_to_do_count(self, obj):
        return Task.objects.filter(board=obj.id, status=Task.TaskStatus.TODO).count()

    def get_tasks_high_prio_count(self, obj):
        return Task.objects.filter(
            board=obj.id, priority=Task.TaskPriority.HIGH
        ).count()
