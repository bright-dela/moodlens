from datetime import timedelta
from django.utils import timezone
from django.db.models import Avg, Count
from collections import Counter
from moods.models import MoodCheckIn


class InsightsService:
    def __init__(self, user):
        self.user = user

    def get_weekly_trend(self):
        end_date = timezone.now()
        start_date = end_date - timedelta(days=6)

        moods = MoodCheckIn.objects.filter(
            user=self.user, created_at__gte=start_date, created_at__lte=end_date
        ).order_by("created_at")

        trend = []
        for i in range(7):
            day = start_date + timedelta(days=i)
            day_moods = [m for m in moods if m.created_at.date() == day.date()]

            if day_moods:
                avg_score = avg_score = sum(m.mood_score for m in day_moods) / len(
                    day_moods
                )
                most_common_mood = Counter(
                    [m.emoji_mood for m in day_moods]
                ).most_common(1)[0][0]
            else:
                avg_score = None
                most_common_mood = None

            trend.append(
                {
                    "date": day.strftime("%Y-%m-%d"),
                    "avg_score": round(avg_score, 2) if avg_score else None,
                    "mood": most_common_mood,
                    "count": len(day_moods),
                }
            )

        return trend

    def get_monthly_trend(self):
        end_date = timezone.now()
        start_date = end_date - timedelta(days=29)

        moods = MoodCheckIn.objects.filter(
            user=self.user, created_at__gte=start_date, created_at__lte=end_date
        ).order_by("created_at")

        trend = []
        for i in range(30):
            day = start_date + timedelta(days=i)
            day_moods = [m for m in moods if m.created_at.date() == day.date()]

            if day_moods:
                avg_score = sum(m.mood_score for m in day_moods) / len(day_moods)
                most_common_mood = Counter(
                    [m.emoji_mood for m in day_moods]
                ).most_common(1)[0][0]
            else:
                avg_score = None
                most_common_mood = None

            trend.append(
                {
                    "date": day.strftime("%Y-%m-%d"),
                    "avg_score": round(avg_score, 2) if avg_score else None,
                    "mood": most_common_mood,
                    "count": len(day_moods),
                }
            )

        return trend

    def get_trigger_correlations(self):
        moods = MoodCheckIn.objects.filter(user=self.user).order_by("-created_at")[:100]

        trigger_moods = {}
        for mood in moods:
            for trigger in mood.triggers:
                if trigger not in trigger_moods:
                    trigger_moods[trigger] = []
                trigger_moods[trigger].append(mood.mood_score)

        correlations = []
        for trigger, scores in trigger_moods.items():
            avg_score = sum(scores) / len(scores)
            correlations.append(
                {
                    "trigger": trigger,
                    "avg_mood_score": round(avg_score, 2),
                    "frequency": len(scores),
                }
            )

        correlations.sort(key=lambda x: x["frequency"], reverse=True)
        return correlations[:10]

    def get_recommendations(self):
        recent_moods = MoodCheckIn.objects.filter(user=self.user).order_by(
            "-created_at"
        )[:7]

        if not recent_moods:
            return [
                {
                    "activity": "Daily Mood Check-in",
                    "description": "Start tracking your mood to receive personalized recommendations.",
                    "icon": "📝",
                }
            ]

        avg_score = sum(m.mood_score for m in recent_moods) / len(recent_moods)

        recommendations = []

        if avg_score < 2.5:
            recommendations.extend(
                [
                    {
                        "activity": "5-Minute Breathing Exercise",
                        "description": "Try box breathing: inhale 4s, hold 4s, exhale 4s, hold 4s.",
                        "icon": "🫁",
                    },
                    {
                        "activity": "Connect with Someone",
                        "description": "Reach out to a friend or family member for a quick chat.",
                        "icon": "💬",
                    },
                    {
                        "activity": "Take a Walk",
                        "description": "A 10-minute walk outdoors can boost your mood significantly.",
                        "icon": "🚶",
                    },
                ]
            )
        elif avg_score < 3.5:
            recommendations.extend(
                [
                    {
                        "activity": "Gratitude Journal",
                        "description": "Write down three things you are grateful for today.",
                        "icon": "📔",
                    },
                    {
                        "activity": "Mindful Moment",
                        "description": "Take 3 deep breaths and notice how your body feels right now.",
                        "icon": "🧘",
                    },
                    {
                        "activity": "Creative Break",
                        "description": "Spend 15 minutes on a hobby or creative activity you enjoy.",
                        "icon": "🎨",
                    },
                ]
            )
        else:
            recommendations.extend(
                [
                    {
                        "activity": "Share Your Joy",
                        "description": "Your mood is great! Consider spreading positivity to others.",
                        "icon": "✨",
                    },
                    {
                        "activity": "Reflect on Success",
                        "description": "Think about what contributed to your positive mood.",
                        "icon": "💭",
                    },
                    {
                        "activity": "Keep the Momentum",
                        "description": "Continue the activities and habits that are working for you.",
                        "icon": "🎯",
                    },
                ]
            )

        return recommendations[:3]
