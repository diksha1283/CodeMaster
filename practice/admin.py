from django.contrib import admin
from .models import (
    CodingQuestion,
    TestCase,
    SolvedQuestion,
    CodingActivity,
    DailyChallenge
)


@admin.register(CodingQuestion)
class CodingQuestionAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'difficulty')
    list_filter = ('difficulty',)
    search_fields = ('title',)


@admin.register(TestCase)
class TestCaseAdmin(admin.ModelAdmin):
    list_display = ('id', 'question', 'input_data', 'expected_output')


@admin.register(SolvedQuestion)
class SolvedQuestionAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'question', 'solved_at')
    list_filter = ('solved_at',)


@admin.register(CodingActivity)
class CodingActivityAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'activity_date')
    list_filter = ('activity_date',)


@admin.register(DailyChallenge)
class DailyChallengeAdmin(admin.ModelAdmin):
    list_display = ('id', 'question', 'challenge_date', 'points')
    list_filter = ('challenge_date',)
    search_fields = ('question__title',)
    ordering = ('-challenge_date',)