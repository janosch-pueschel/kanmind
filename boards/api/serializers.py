from django.contrib.auth import get_user_model
from rest_framework import serializers

from boards.api.fields import PrimaryKeyRelatedFieldOr404
from boards.models import Board, Comment, Task
from user_auth.models import CustomUser

User = get_user_model()


class BoardSerializer(serializers.ModelSerializer):
    """Serialize board summaries."""

    member_count = serializers.SerializerMethodField(read_only=True)
    ticket_count = serializers.SerializerMethodField(read_only=True)
    tasks_to_do_count = serializers.SerializerMethodField(read_only=True)
    tasks_high_prio_count = serializers.SerializerMethodField(read_only=True)
    members = serializers.PrimaryKeyRelatedField(
        many=True, queryset=User.objects.all(), write_only=True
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


class CustomUserSerializer(serializers.ModelSerializer):
    """Serialize the public user details exposed by the API."""

    class Meta:
        model = User
        fields = ["id", "email", "fullname"]


class TaskSerializer(serializers.ModelSerializer):
    """Serialize tasks and ensure assignees and reviewers belong to the task's board."""

    board = PrimaryKeyRelatedFieldOr404(
        queryset=Board.objects.all(), not_found_message="Board does not exist."
    )
    comments_count = serializers.SerializerMethodField(read_only=True)
    assignee = CustomUserSerializer(read_only=True)
    reviewer = CustomUserSerializer(read_only=True)
    assignee_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        write_only=True,
        source="assignee",
        required=False,
        allow_null=True,
    )
    reviewer_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        write_only=True,
        source="reviewer",
        required=False,
        allow_null=True,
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
            "assignee_id",
            "reviewer_id",
        ]
        read_only_fields = ["id"]

    def get_comments_count(self, obj):
        return Comment.objects.filter(task=obj.id).count()

    def validate(self, data):
        board = data.get("board")

        if board is None:
            board = self.instance.board

        board_members = board.members.all()
        assignee = data.get("assignee")
        reviewer = data.get("reviewer")

        if assignee is not None and not assignee in board_members:
            raise serializers.ValidationError("Assignee needs to be member of board.")

        if reviewer is not None and not reviewer in board_members:
            raise serializers.ValidationError("Reviewer needs to be member of board.")

        return data


class BoardDetailSerializer(serializers.ModelSerializer):
    """Serialize a board with details on its members and tasks."""

    members = CustomUserSerializer(many=True, read_only=True)
    tasks = TaskSerializer(many=True, read_only=True)

    class Meta:
        model = Board
        fields = ["id", "title", "owner_id", "members", "tasks"]


class BoardUpdateSerializer(serializers.ModelSerializer):
    """Serialize board updates and return details on its owner and members."""

    members = serializers.PrimaryKeyRelatedField(
        many=True, queryset=User.objects.all(), write_only=True
    )
    members_data = CustomUserSerializer(many=True, read_only=True, source="members")
    owner_data = CustomUserSerializer(read_only=True, source="owner")

    class Meta:
        model = Board
        fields = ["id", "title", "members", "members_data", "owner_data"]
        read_only_fields = ["id"]


class TaskUpdateSerializer(TaskSerializer):
    """Serialize task updates without board or comment-count fields."""

    class Meta(TaskSerializer.Meta):
        fields = [
            field
            for field in TaskSerializer.Meta.fields
            if field != "board" and field != "comments_count"
        ]


class CommentSerializer(serializers.ModelSerializer):
    """Serialize task comments."""

    author = serializers.SlugRelatedField(read_only=True, slug_field="fullname")

    class Meta:
        model = Comment
        fields = ["id", "created_at", "author", "content"]
        read_only_fields = ["id", "created_at"]


class EmailSerializer(serializers.ModelSerializer):
    """Serialize a user lookup by email address."""

    class Meta:
        model = User
        fields = ["id", "email", "fullname"]
        read_only_fields = ["id", "fullname"]
        extra_kwargs = {"email": {"required": True}}
