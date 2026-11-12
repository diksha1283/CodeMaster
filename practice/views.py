from django.contrib.auth.models import User
from django.db.models import Count
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.views.decorators.http import require_POST
from django.utils import timezone

from datetime import date, timedelta
import calendar
import requests

from .models import (
    CodingQuestion,
    SolvedQuestion,
    TestCase,
    CodingActivity,
    DailyChallenge,
    DailyChallengeCompletion,
    Notification
)


# =====================================
# NOTIFICATION HELPER
# =====================================

def create_notification_once(user, title, message, notification_type):

    notification, created = Notification.objects.get_or_create(
        user=user,
        title=title,
        notification_type=notification_type,
        defaults={
            'message': message
        }
    )

    return notification, created


# =====================================
# STREAK NOTIFICATIONS
# =====================================

def check_streak_notifications(user):

    activity_dates = CodingActivity.objects.filter(
        user=user
    ).values_list(
        'activity_date',
        flat=True
    )

    current_streak, longest_streak = calculate_streak(
        activity_dates
    )

    milestones = [7, 15, 30, 100]

    if current_streak in milestones:

        create_notification_once(
            user,
            f'{current_streak}-Day Streak!',
            f'Congratulations! You coded for {current_streak} consecutive days!',
            'streak'
        )


# =====================================
# BADGE NOTIFICATIONS
# =====================================

def check_badge_notifications(user):

    solved = SolvedQuestion.objects.filter(
        user=user
    )

    total_solved = solved.count()

    easy_count = solved.filter(
        question__difficulty='Easy'
    ).count()

    medium_count = solved.filter(
        question__difficulty='Medium'
    ).count()

    hard_count = solved.filter(
        question__difficulty='Hard'
    ).count()

    badges = [
        (1, 'First Problem Solved'),
        (5, '5 Problems Completed'),
        (10, '10 Problems Completed'),
        (25, 'Coding Champion'),
    ]

    for required, badge_name in badges:

        if total_solved >= required:

            create_notification_once(
                user,
                f'🏆 {badge_name}',
                f'Congratulations! You unlocked the {badge_name} badge!',
                'badge'
            )

    difficulty_badges = [
        (easy_count, 'Easy Level Master'),
        (medium_count, 'Medium Level Master'),
        (hard_count, 'Hard Level Master'),
    ]

    for completed, badge_name in difficulty_badges:

        if completed >= 5:

            create_notification_once(
                user,
                f'🏆 {badge_name}',
                f'Congratulations! You unlocked the {badge_name} badge!',
                'badge'
            )


# =====================================
# HELPER: RECORD CODING ACTIVITY
# =====================================

def record_coding_activity(user):

    today = timezone.localdate()

    CodingActivity.objects.get_or_create(
        user=user,
        activity_date=today
    )

    check_streak_notifications(user)


# =====================================
# HELPER: COMPLETE DAILY CHALLENGE
# =====================================

def complete_daily_challenge(user, question):

    today = timezone.localdate()

    challenge = DailyChallenge.objects.filter(
        question=question,
        challenge_date=today
    ).first()

    if challenge:

        completion, created = DailyChallengeCompletion.objects.get_or_create(
            user=user,
            challenge=challenge
        )

        if created:

            Notification.objects.create(
                user=user,
                title='Daily Challenge Completed!',
                message=(
                    f'Congratulations! You completed today’s challenge '
                    f'and earned {challenge.points} points!'
                ),
                notification_type='challenge'
            )


# =====================================
# CALCULATE CODING STREAK
# =====================================

def calculate_streak(activity_dates):

    today = timezone.localdate()

    dates = set(activity_dates)

    current_streak = 0

    if today in dates:

        check_date = today

    elif today - timedelta(days=1) in dates:

        check_date = today - timedelta(days=1)

    else:

        check_date = None

    if check_date:

        while check_date in dates:

            current_streak += 1

            check_date -= timedelta(days=1)

    longest_streak = 0

    temp_streak = 0

    previous_date = None

    for activity_date in sorted(dates):

        if previous_date is None:

            temp_streak = 1

        elif activity_date == previous_date + timedelta(days=1):

            temp_streak += 1

        else:

            temp_streak = 1

        longest_streak = max(
            longest_streak,
            temp_streak
        )

        previous_date = activity_date

    return current_streak, longest_streak


# =====================================
# HOME PAGE
# =====================================

def home(request):

    questions = CodingQuestion.objects.all()

    total_questions = questions.count()

    solved_count = 0

    current_streak = 0

    longest_streak = 0

    total_coding_days = 0

    if request.user.is_authenticated:

        solved_count = SolvedQuestion.objects.filter(
            user=request.user
        ).count()

        activity_dates = CodingActivity.objects.filter(
            user=request.user
        ).values_list(
            'activity_date',
            flat=True
        )

        current_streak, longest_streak = calculate_streak(
            activity_dates
        )

        total_coding_days = CodingActivity.objects.filter(
            user=request.user
        ).count()

    unsolved_count = total_questions - solved_count

    progress = 0

    if total_questions > 0:

        progress = round(
            (solved_count / total_questions) * 100
        )

    unread_count = 0

    if request.user.is_authenticated:

        unread_count = Notification.objects.filter(
            user=request.user,
            is_read=False
        ).count()

    return render(request, 'practice/home.html', {

        'questions': questions,

        'total_questions': total_questions,

        'solved_count': solved_count,

        'unsolved_count': unsolved_count,

        'progress': progress,

        'current_streak': current_streak,

        'longest_streak': longest_streak,

        'total_coding_days': total_coding_days,

        'unread_count': unread_count,

    })


# =====================================
# QUESTION DETAILS
# =====================================

def question_detail(request, id):

    question = get_object_or_404(
        CodingQuestion,
        id=id
    )

    is_solved = False

    if request.user.is_authenticated:

        is_solved = SolvedQuestion.objects.filter(
            user=request.user,
            question=question
        ).exists()

    return render(request, 'practice/detail.html', {

        'question': question,

        'is_solved': is_solved,

    })


# =====================================
# MARK QUESTION AS SOLVED
# =====================================

@login_required
@require_POST
def mark_solved(request, id):

    question = get_object_or_404(CodingQuestion, id=id)

    solved, created = SolvedQuestion.objects.get_or_create(
        user=request.user,
        question=question
    )

    if created:

        # Record coding activity
        record_coding_activity(request.user)

        # Check badge notifications
        check_badge_notifications(request.user)

        # Calculate points
        points = 10

        if question.difficulty == 'Medium':
            points = 20
        elif question.difficulty == 'Hard':
            points = 30

        # Create question solved notification
        create_notification_once(
            request.user,
            f'Question Solved: {question.title}',
            f'Congratulations! You solved "{question.title}" and earned {points} points.',
            'solved'
        )

        # Create points notification
        create_notification_once(
            request.user,
            f'Points Earned: {question.title}',
            f'You earned {points} points for solving "{question.title}".',
            'points'
        )

        # Check daily challenge completion
        complete_daily_challenge(request.user, question)

    return redirect('question_detail', id=id)

# =====================================
# MY SOLVED QUESTIONS
# =====================================

@login_required
def my_solved_questions(request):

    solved_questions = SolvedQuestion.objects.filter(
        user=request.user
    ).select_related('question')

    return render(request, 'practice/solved.html', {

        'solved_questions': solved_questions,

    })


# =====================================
# USER REGISTRATION
# =====================================

def register(request):

    if request.method == 'POST':

        form = UserCreationForm(request.POST)

        if form.is_valid():

            user = form.save()

            login(request, user)

            return redirect('home')

    else:

        form = UserCreationForm()

    return render(request, 'practice/register.html', {

        'form': form,

    })


# =====================================
# USER LOGIN
# =====================================

def user_login(request):

    if request.method == 'POST':

        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():

            login(request, form.get_user())

            return redirect('home')

    else:

        form = AuthenticationForm()

    return render(request, 'practice/login.html', {

        'form': form,

    })


# =====================================
# USER LOGOUT
# =====================================

def user_logout(request):

    logout(request)

    return redirect('home')


# =====================================
# RUN CODE USING JUDGE0
# =====================================

@require_POST
@login_required
def run_code(request):

    language = request.POST.get('language')

    source_code = request.POST.get(
        'source_code',
        ''
    )

    stdin = request.POST.get('stdin', '')

    question_id = request.POST.get('question_id')

    language_ids = {

        'python': 100,

        'java': 91,

        'cpp': 105,

    }

    if language not in language_ids:

        return render(request, 'practice/output.html', {

            'output': '',

            'error': 'Please select a valid language.',

            'status': 'Invalid Language',

        })

    if not source_code.strip():

        return render(request, 'practice/output.html', {

            'output': '',

            'error': 'Please enter some code.',

            'status': 'Empty Code',

        })

    question = get_object_or_404(
        CodingQuestion,
        id=question_id
    )

    test_cases = TestCase.objects.filter(
        question=question
    )

    if test_cases.exists():

        inputs = [

            {
                'input': tc.input_data,
                'expected': tc.expected_output,
            }

            for tc in test_cases

        ]

    else:

        inputs = [{

            'input': stdin,

            'expected': None,

        }]

    results = []

    passed_count = 0

    failed_count = 0

    try:

        for index, test in enumerate(inputs, start=1):

            response = requests.post(

                'https://ce.judge0.com/submissions?base64_encoded=false&wait=true',

                json={

                    'language_id': language_ids[language],

                    'source_code': source_code,

                    'stdin': test['input'],

                },

                timeout=60

            )

            response.raise_for_status()

            result = response.json()

            actual_output = (
                result.get('stdout') or ''
            ).strip()

            error = (

                result.get('stderr')

                or result.get('compile_output')

                or ''

            )

            judge_status = result.get(
                'status', {}
            ).get(
                'description',
                'Unknown'
            )

            if test['expected'] is None:

                passed = judge_status == 'Accepted'

                final_status = judge_status

            else:

                passed = (

                    judge_status == 'Accepted'

                    and actual_output == test['expected'].strip()

                )

                final_status = (

                    'Passed' if passed

                    else 'Failed'

                )

            if passed:

                passed_count += 1

            else:

                failed_count += 1

            results.append({

                'test_number': index,

                'input': test['input'],

                'expected': test['expected'],

                'actual': actual_output,

                'status': final_status,

                'error': error,

                'passed': passed,

            })

        if failed_count == 0 and test_cases.exists():

            status = 'Accepted'

            solved, created = SolvedQuestion.objects.get_or_create(

                user=request.user,

                question=question

            )

            record_coding_activity(request.user)

            if created:

                check_badge_notifications(request.user)

            complete_daily_challenge(
                request.user,
                question
            )

        elif not test_cases.exists():

            status = results[0]['status']

            if status == 'Accepted':

                record_coding_activity(request.user)

        else:

            status = 'Wrong Answer'

        return render(request, 'practice/output.html', {

            'output': results[-1]['actual'] if results else '',

            'error': '',

            'status': status,

            'results': results,

            'passed_count': passed_count,

            'failed_count': failed_count,

            'total_count': len(inputs),

        })

    except requests.RequestException:

        return render(request, 'practice/output.html', {

            'output': '',

            'error': 'Unable to connect to Judge0. Please try again.',

            'status': 'Connection Error',

        })

    except ValueError:

        return render(request, 'practice/output.html', {

            'output': '',

            'error': 'Invalid response received from Judge0.',

            'status': 'Execution Error',

        })


# =====================================
# DAILY CODING CHALLENGE
# =====================================

@login_required
def daily_challenge(request):

    today = timezone.localdate()

    challenge = DailyChallenge.objects.filter(

        challenge_date=today

    ).select_related('question').first()

    is_completed = False

    if challenge:

        is_completed = DailyChallengeCompletion.objects.filter(

            user=request.user,

            challenge=challenge

        ).exists()

        if not is_completed:

            is_completed = SolvedQuestion.objects.filter(

                user=request.user,

                question=challenge.question,

                solved_at__date=challenge.challenge_date

            ).exists()

        # CREATE DAILY REMINDER ONLY ONCE PER DAY

        if not is_completed:

            reminder_exists = Notification.objects.filter(

                user=request.user,

                notification_type='reminder',

                created_at__date=today

            ).exists()

            if not reminder_exists:

                Notification.objects.create(

                    user=request.user,

                    title='Daily Coding Reminder',

                    message=(
                        'Your daily coding challenge is waiting! '
                        'Complete it to earn points.'
                    ),

                    notification_type='reminder'

                )

    return render(

        request,

        'practice/daily_challenge.html',

        {

            'challenge': challenge,

            'today': today,

            'is_completed': is_completed,

        }

    )


# =====================================
# DAILY CHALLENGE CALENDAR
# =====================================

@login_required
def daily_challenge_calendar(request):

    today = timezone.localdate()

    try:

        year = int(
            request.GET.get('year', today.year)
        )

        month = int(
            request.GET.get('month', today.month)
        )

        if month < 1 or month > 12:

            raise ValueError

        if year < 2000 or year > 2100:

            raise ValueError

    except (ValueError, TypeError):

        year = today.year

        month = today.month

    cal = calendar.Calendar(firstweekday=6)

    challenges = DailyChallenge.objects.filter(

        challenge_date__year=year,

        challenge_date__month=month

    ).select_related('question')

    challenge_map = {

        challenge.challenge_date: challenge

        for challenge in challenges

    }

    completions = DailyChallengeCompletion.objects.filter(

        user=request.user,

        challenge__in=challenges

    ).select_related('challenge')

    completed_ids = {

        completion.challenge_id

        for completion in completions

    }

    weeks = []

    for week in cal.monthdayscalendar(year, month):

        week_data = []

        for day in week:

            if day == 0:

                week_data.append(None)

                continue

            current_date = date(
                year,
                month,
                day
            )

            challenge = challenge_map.get(current_date)

            status = 'no-challenge'

            is_completed = False

            if challenge:

                is_completed = challenge.id in completed_ids

                if not is_completed:

                    is_completed = SolvedQuestion.objects.filter(

                        user=request.user,

                        question=challenge.question,

                        solved_at__date=current_date

                    ).exists()

                if is_completed:

                    status = 'completed'

                elif current_date == today:

                    status = 'today'

                elif current_date < today:

                    status = 'missed'

                else:

                    status = 'upcoming'

            elif current_date == today:

                status = 'today'

            week_data.append({

                'day': day,

                'date': current_date,

                'status': status,

                'challenge': challenge,

                'completed': is_completed,

            })

        weeks.append(week_data)

    total_challenges = challenges.count()

    completed_count = 0

    missed_count = 0

    points_earned = 0

    for challenge in challenges:

        was_completed = challenge.id in completed_ids

        if not was_completed:

            was_completed = SolvedQuestion.objects.filter(

                user=request.user,

                question=challenge.question,

                solved_at__date=challenge.challenge_date

            ).exists()

        if was_completed:

            completed_count += 1

            points_earned += challenge.points

        elif challenge.challenge_date < today:

            missed_count += 1

    completion_percentage = 0

    if total_challenges > 0:

        completion_percentage = round(

            (completed_count / total_challenges) * 100

        )

    context = {

        'weeks': weeks,

        'month_name': calendar.month_name[month],

        'year': year,

        'month': month,

        'today': today,

        'total_challenges': total_challenges,

        'completed_count': completed_count,

        'missed_count': missed_count,

        'points_earned': points_earned,

        'completion_percentage': completion_percentage,

        'previous_month': month - 1 if month > 1 else 12,

        'previous_year': year if month > 1 else year - 1,

        'next_month': month + 1 if month < 12 else 1,

        'next_year': year if month < 12 else year + 1,

    }

    return render(

        request,

        'practice/challenge_calendar.html',

        context

    )
# =====================================
# LEADERBOARD
# =====================================

def leaderboard(request):

    users = User.objects.annotate(

        solved_count=Count('solvedquestion')

    ).order_by(

        '-solved_count',

        'username'

    )

    return render(request, 'practice/leaderboard.html', {

        'users': users,

    })


# =====================================
# USER PROFILE AND ACHIEVEMENTS
# =====================================

@login_required
def profile(request):

    solved_questions = SolvedQuestion.objects.filter(

        user=request.user

    ).select_related('question')

    total_solved = solved_questions.count()

    easy_solved = solved_questions.filter(

        question__difficulty='Easy'

    ).count()

    medium_solved = solved_questions.filter(

        question__difficulty='Medium'

    ).count()

    hard_solved = solved_questions.filter(

        question__difficulty='Hard'

    ).count()

    # CODING STREAK

    activity_dates = list(

        CodingActivity.objects.filter(

            user=request.user

        ).values_list(

            'activity_date',

            flat=True

        )

    )

    current_streak, longest_streak = calculate_streak(

        activity_dates

    )

    total_coding_days = len(activity_dates)

    today_active = timezone.localdate() in set(activity_dates)

    # PROGRESS

    total_questions = CodingQuestion.objects.count()

    progress = 0

    if total_questions > 0:

        progress = round(

            (total_solved / total_questions) * 100

        )

    # POINTS

    points = (

        easy_solved * 10

        + medium_solved * 20

        + hard_solved * 30

    )

    # LEADERBOARD RANK

    users = User.objects.annotate(

        solved_count=Count('solvedquestion')

    )

    user_rank = users.filter(

        solved_count__gt=total_solved

    ).count() + 1

    # ACHIEVEMENTS

    achievements = []

    question_badges = [

        (1, 'First Problem Solved', '🥉',

         'Solve your first coding problem!'),

        (5, '5 Problems Completed', '⭐',

         'Solve 5 coding problems.'),

        (10, '10 Problems Completed', '🏆',

         'Solve 10 coding problems.'),

        (25, 'Coding Champion', '👑',

         'Solve 25 coding problems.'),

    ]

    for count, name, icon, description in question_badges:

        achievements.append({

            'name': name,

            'icon': icon,

            'description': description,

            'unlocked': total_solved >= count,

        })

    difficulty_badges = [

        (easy_solved, 5, 'Easy Level Master', '🌱',

         'Solve 5 Easy problems.'),

        (medium_solved, 5, 'Medium Level Master', '🔥',

         'Solve 5 Medium problems.'),

        (hard_solved, 5, 'Hard Level Master', '💎',

         'Solve 5 Hard problems.'),

    ]

    for completed, required, name, icon, description in difficulty_badges:

        achievements.append({

            'name': name,

            'icon': icon,

            'description': description,

            'unlocked': completed >= required,

        })

    # STREAK BADGES

    streak_badges = [

        (7, 'Beginner Coder', '🥉'),

        (15, 'Dedicated Coder', '🥈'),

        (30, 'Coding Champion', '🥇'),

        (100, 'Master Coder', '💎'),

    ]

    for days, name, icon in streak_badges:

        achievements.append({

            'name': name,

            'icon': icon,

            'description': f'Maintain a {days}-day coding streak.',

            'unlocked': longest_streak >= days,

        })

    # NEXT BADGE PROGRESS

    next_badge = None

    for days, name, icon in streak_badges:

        if longest_streak < days:

            badge_progress = min(

                100,

                round((current_streak / days) * 100)

            )

            next_badge = {

                'name': name,

                'icon': icon,

                'target': days,

                'progress': badge_progress,

                'remaining': max(0, days - current_streak),

            }

            break

    # CELEBRATION

    congratulations = None

    if today_active and current_streak in [7, 15, 30, 100]:

        congratulations = (

            f'Congratulations! You achieved a '

            f'{current_streak}-day coding streak!'

        )

    is_master_coder = (

        today_active and current_streak >= 100
        )

    # UNREAD NOTIFICATIONS

    unread_count = Notification.objects.filter(

        user=request.user,

        is_read=False

    ).count()

    context = {

        'total_solved': total_solved,

        'easy_solved': easy_solved,

        'medium_solved': medium_solved,

        'hard_solved': hard_solved,

        'total_questions': total_questions,

        'progress': progress,

        'points': points,

        'user_rank': user_rank,

        'achievements': achievements,

        'current_streak': current_streak,

        'longest_streak': longest_streak,

        'total_coding_days': total_coding_days,

        'next_badge': next_badge,

        'congratulations': congratulations,

        'is_master_coder': is_master_coder,

        'unread_count': unread_count,

    }

    return render(

        request,

        'practice/profile.html',

        context

    )
# =====================================
# NOTIFICATIONS
# =====================================

@login_required
def notifications(request):

    user_notifications = Notification.objects.filter(
        user=request.user
    ).order_by('-created_at')

    unread_count = user_notifications.filter(
        is_read=False
    ).count()

    total_count = user_notifications.count()

    read_count = user_notifications.filter(
        is_read=True
    ).count()

    return render(
        request,
        'practice/notifications.html',
        {
            'notifications': user_notifications,
            'unread_count': unread_count,
            'total_count': total_count,
            'read_count': read_count,
        }
    )

# =====================================
# MARK NOTIFICATION AS READ
# =====================================

@login_required
@require_POST
def mark_notification_read(request, id):

    notification = get_object_or_404(
        Notification,
        id=id,
        user=request.user
    )

    notification.is_read = True
    notification.save(update_fields=['is_read'])

    return redirect('notifications')
# =====================================
# DELETE INDIVIDUAL NOTIFICATION
# =====================================

@login_required
@require_POST
def delete_notification(request, id):

    notification = get_object_or_404(
        Notification,
        id=id,
        user=request.user
    )

    notification.delete()

    return redirect('notifications')

# =====================================
# DELETE ALL NOTIFICATIONS
# =====================================

@login_required
@require_POST
def delete_all_notifications(request):

    Notification.objects.filter(
        user=request.user
    ).delete()

    return redirect('notifications')


# =====================================
# MARK ALL NOTIFICATIONS AS READ
# =====================================

@login_required
@require_POST
def mark_all_notifications_read(request):

    Notification.objects.filter(
        user=request.user,
        is_read=False
    ).update(is_read=True)

    return redirect('notifications')