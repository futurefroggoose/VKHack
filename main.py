import pandas as pd
import numpy as np
import datetime as dt
from faker import Faker
import os

fake = Faker('ru_RU')
np.random.seed(42)


def generate_users(n_users=2000, start_date='2024-01-01', end_date='2024-03-01'):
    users = []
    start_dt = dt.datetime.strptime(start_date, '%Y-%m-%d').date()
    end_dt = dt.datetime.strptime(end_date, '%Y-%m-%d').date()

    for user_id in range(n_users):
        reg_date = fake.date_between(start_date=start_dt, end_date=end_dt)
        users.append({
            'user_id': user_id,
            'registration_date': reg_date,
            'cohort': pd.to_datetime(reg_date).to_period('M'),
            'acquisition_channel': np.random.choice(
                ['organic', 'context_ads', 'social', 'referral'],
                p=[0.4, 0.3, 0.2, 0.1]
            ),
            'city': np.random.choice(['Moscow', 'SPb', 'Kazan', 'Other'], p=[0.5, 0.25, 0.15, 0.1]),
            'is_premium': np.random.binomial(1, 0.15)
        })
    return pd.DataFrame(users)


def generate_events(users_df, avg_events_per_user=8):
    events = []
    funnel_steps = ['view_restaurant', 'add_to_cart', 'checkout_start', 'payment', 'order_completed']
    stop_probs = [0.40, 0.15, 0.10, 0.05, 0.30]

    for _, user in users_df.iterrows():
        reg_date = pd.to_datetime(user['registration_date'])
        n_events = np.random.poisson(avg_events_per_user)

        for _ in range(n_events):
            max_step = np.random.choice(len(funnel_steps), p=stop_probs)

            for step_idx in range(max_step + 1):
                event_time = reg_date + pd.Timedelta(
                    days=np.random.exponential(2),
                    hours=np.random.randint(0, 24)
                )
                if event_time > pd.Timestamp('2024-03-31'):
                    continue

                events.append({
                    'event_id': len(events),
                    'user_id': user['user_id'],
                    'event_name': funnel_steps[step_idx],
                    'event_time': event_time,
                    'order_value': np.random.exponential(750) if step_idx >= 3 else 0,
                    'restaurant_category': np.random.choice(
                        ['pizza', 'sushi', 'burgers', 'healthy', 'other'],
                        p=[0.3, 0.25, 0.2, 0.15, 0.1]
                    )
                })
    return pd.DataFrame(events)


def generate_ab_test(n_users=1000, conversion_rate_a=0.28, conversion_rate_b=0.35):
    ab_data = []
    for user_id in range(n_users):
        group = np.random.choice(['A', 'B'])
        conv_rate = conversion_rate_a if group == 'A' else conversion_rate_b
        converted = np.random.binomial(1, conv_rate)
        ab_data.append({
            'user_id': user_id,
            'group': group,
            'converted': converted,
            'revenue': np.random.exponential(800) if converted else 0,
            'session_duration_sec': np.random.exponential(180)
        })
    return pd.DataFrame(ab_data)


def save_all_data(path='data/raw'):
    os.makedirs(path, exist_ok=True)

    print("Генерация пользователей...")
    users = generate_users()
    users.to_csv(f'{path}/users.csv', index=False)

    print("Генерация событий...")
    events = generate_events(users)
    events.to_csv(f'{path}/events.csv', index=False)

    print("Генерация A/B-теста...")
    ab_test = generate_ab_test()
    ab_test.to_csv(f'{path}/ab_test.csv', index=False)

    print(f"Данные сохранены в {path}/")
    return users, events, ab_test


if __name__ == "__main__":
    save_all_data()