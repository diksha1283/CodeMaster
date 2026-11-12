from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class CodingQuestion(models.Model):

    DIFFICULTY_CHOICES = [
        ('Easy', 'Easy'),
        ('Medium', 'Medium'),
        ('Hard', 'Hard'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()

    difficulty = models.CharField(
        max_length=10,
        choices=DIFFICULTY_CHOICES
    )

    sample_input = models.TextField()
    sample_output = models.TextField()

    def __str__(self):
        return self.title


class SolvedQuestion(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    question = models.ForeignKey(
        CodingQuestion,
        on_delete=models.CASCADE
    )

    solved_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'question')

    def __str__(self):
        return f"{self.user.username} - {self.question.title}"


class TestCase(models.Model):

    question = models.ForeignKey(
        CodingQuestion,
        on_delete=models.CASCADE,
        related_name='test_cases'
    )

    input_data = models.TextField()
    expected_output = models.TextField()

    def __str__(self):
        return f"Test Case - {self.question.title}"


class CodingActivity(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    activity_date = models.DateField(
        default=timezone.localdate
    )

    class Meta:
        unique_together = ('user', 'activity_date')
        ordering = ['-activity_date']

    def __str__(self):
        return f"{self.user.username} - {self.activity_date}"


class DailyChallenge(models.Model):

    question = models.ForeignKey(
        CodingQuestion,
        on_delete=models.CASCADE
    )

    challenge_date = models.DateField(
        unique=True
    )

    points = models.IntegerField(default=10)

    def __str__(self):
        return f"Daily Challenge - {self.challenge_date}"


class DailyChallengeCompletion(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    challenge = models.ForeignKey(
        DailyChallenge,
        on_delete=models.CASCADE
    )

    completed_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        unique_together = ('user', 'challenge')
        ordering = ['-completed_at']

    def __str__(self):
        return (
            f"{self.user.username} - "
            f"{self.challenge.challenge_date}"
        )
class Notification(models.Model):

    NOTIFICATION_TYPES = [
        ('badge', 'Badge Unlocked'),
        ('streak', 'Streak Milestone'),
        ('challenge', 'Challenge Completed'),
        ('reminder', 'Daily Reminder'),
        ('solved', 'Question Solved'),
        ('points', 'Points Earned'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications'
    )

    title = models.CharField(max_length=200)

    message = models.TextField()

    notification_type = models.CharField(
        max_length=20,
        choices=NOTIFICATION_TYPES
    )

    is_read = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.title}"