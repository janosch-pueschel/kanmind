from rest_framework import serializers

from boards.models import Board, Comment, Task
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


class TaskSerializer(serializers.ModelSerializer):
    comments_count = serializers.SerializerMethodField(read_only=True)
    assignee = serializers.PrimaryKeyRelatedField(
        queryset=CustomUser.objects.all(),
    )
    reviewer = serializers.PrimaryKeyRelatedField(
        queryset=CustomUser.objects.all(),
    )

    class Meta:
        model = Task
        fields = [
            "id",
            "board",
            "title",
            "description",
            "status",
            "priority",
            "assignee",
            "reviewer",
            "due_date",
            "comments_count",
        ]

    def get_comments_count(self, obj):
        return Comment.objects.filter(task=obj.id).count()


class CustomUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ["id", "email", "fullname"]


class BoardDetailSerializer(serializers.ModelSerializer):
    members = CustomUserSerializer(many=True, read_only=True)
    tasks = TaskSerializer(many=True, read_only=True)

    class Meta:
        model = Board
        fields = ["id", "title", "owner_id", "members", "tasks"]


class BoardUpdateSerializer(serializers.ModelSerializer):
    members = serializers.PrimaryKeyRelatedField(
        many=True, queryset=CustomUser.objects.all(), write_only=True
    )
    members_data = CustomUserSerializer(many=True, read_only=True, source="members")
    owner_data = CustomUserSerializer(read_only=True, source="owner")

    class Meta:
        model = Board
        fields = ["id", "title", "members", "members_data", "owner_data"]
        read_only_fields = ["id"]
