from flask import Flask, render_template, request, redirect, url_for
from datetime import datetime, timedelta

app = Flask(__name__)

# データ一時保存用
tasks_db = []

def simple_scheduler(tasks):
    priority_map = {'High': 3, 'Medium': 2, 'Low': 1}
    sorted_tasks = sorted(tasks, key=lambda x: (-priority_map[x['priority']], x['duration']))

    current_time = datetime.now()
    if current_time.minute < 30:
        current_time = current_time.replace(minute=30, second=0, microsecond=0)
    else:
        current_time = (current_time + timedelta(hours=1)).replace(minute=0, second=0, microsecond=0)

    scheduled_tasks = []
    for task in sorted_tasks:
        start_str = current_time.strftime('%H:%M')
        end_time = current_time + timedelta(minutes=int(task['duration']))
        end_str = end_time.strftime('%H:%M')
        task['start_time'] = start_str
        task['end_time'] = end_str
        scheduled_tasks.append(task)
        current_time = end_time + timedelta(minutes=5)
    return scheduled_tasks

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/diagnose', methods=['GET', 'POST'])
def diagnose():
    if request.method == 'POST':
        task_name = request.form.get('task_name')
        duration = int(request.form.get('duration'))
        priority = request.form.get('priority')
        deadline = request.form.get('deadline')
        new_task = {
            'id': len(tasks_db) + 1,
            'name': task_name,
            'duration': duration,
            'priority': priority,
            'deadline': deadline
        }
        tasks_db.append(new_task)
        return redirect(url_for('mypage'))
    return render_template('diagnose.html')

@app.route('/mypage')
def mypage():
    scheduled_tasks = simple_scheduler(tasks_db)
    return render_template('mypage.html', tasks=scheduled_tasks)

@app.route('/timer/<int:task_id>')
def timer(task_id):
    target_task = next((t for t in tasks_db if t['id'] == task_id), None)
    return render_template('timer.html', task=target_task)

@app.route('/reset')
def reset():
    global tasks_db
    tasks_db = []
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)