from datetime import datetime, timedelta

def generate_schedule(wake_time, sleep_time, tasks):
    wake = datetime.strptime(wake_time, "%H:%M")
    sleep = datetime.strptime(sleep_time, "%H:%M")
    
    # Handle overnight sleep (e.g., 08:00 to 01:00 next day)
    if sleep <= wake:
        sleep += timedelta(days=1)

    schedule = []
    current = wake

    # Sort by priority (high to low)
    sorted_tasks = sorted(tasks, key=lambda x: -x['priority'])

    for task in sorted_tasks:
        duration = task['duration']
        end_time = current + timedelta(minutes=duration)

        # Stop if not enough time before sleep
        if end_time > sleep:
            break

        schedule.append({
            'task': task['name'],
            'type': task['type'],
            'priority': task['priority'],
            'duration': duration,
            'time': current.strftime("%I:%M %p"),  # Optional for display
            'start': current,
            'end': end_time
        })

        # Update current time with break
        current = end_time + timedelta(minutes=10)

    return schedule
