import sys
import os
import json
from datetime import date, timedelta

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tasks.json')


def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_today_str():
    return date.today().isoformat()


def get_today_tasks(data):
    today = get_today_str()
    return data.get(today, [])


def confirm_today_tasks(data):
    today = get_today_str()
    if today not in data:
        print('=== 今日不拖延 ===')
        print('请先确认今天最重要的 3 件事（最多 3 个）')
        tasks = []
        for i in range(1, 4):
            task = input(f'第 {i} 件事（直接回车结束）: ').strip()
            if not task:
                break
            tasks.append({'id': i, 'content': task, 'done': False})
        if not tasks:
            print('至少需要添加 1 个任务')
            sys.exit(1)
        data[today] = tasks
        save_data(data)
        print(f'已确认今日 {len(tasks)} 个任务，加油！')
        print()
    return data


def cmd_add(data, content):
    confirm_today_tasks(data)
    today = get_today_str()
    tasks = data[today]
    if len(tasks) >= 3:
        print('今日最多只能有 3 个任务，不能再加啦！')
        print('专注于最重要的事吧 🎯')
        sys.exit(1)
    new_id = max([t['id'] for t in tasks]) + 1 if tasks else 1
    tasks.append({'id': new_id, 'content': content, 'done': False})
    data[today] = tasks
    save_data(data)
    print(f'已添加任务: {content}')
    print(f'今日进度: {len(tasks)}/3')


def cmd_list(data, show_all=False):
    confirm_today_tasks(data)
    today = get_today_str()
    if show_all:
        print('=== 所有未完成任务 ===')
        undone = []
        for d_str in sorted(data.keys()):
            for t in data[d_str]:
                if not t['done']:
                    undone.append((d_str, t))
        if not undone:
            print('太棒了！没有未完成的任务 🎉')
            return
        for d_str, t in undone:
            date_label = '今天' if d_str == today else d_str
            status = '✅' if t['done'] else '⬜'
            print(f'{status} [{date_label}] {t["content"]}')
        print()
        print(f'未完成总数: {len(undone)}')
    else:
        tasks = data[today]
        print(f'=== 今日任务 ({today}) ===')
        if not tasks:
            print('暂无任务')
            return
        done_count = sum(1 for t in tasks if t['done'])
        for t in tasks:
            status = '✅' if t['done'] else '⬜'
            print(f'{status} [{t["id"]}] {t["content"]}')
        print()
        print(f'完成进度: {done_count}/{len(tasks)}')


def cmd_done(data, task_id):
    confirm_today_tasks(data)
    today = get_today_str()
    tasks = data[today]
    for t in tasks:
        if t['id'] == task_id:
            if t['done']:
                print('这个任务已经完成啦 🎉')
                return
            t['done'] = True
            data[today] = tasks
            save_data(data)
            print(f'干得漂亮！完成任务: {t["content"]}')
            done_count = sum(1 for t in tasks if t['done'])
            print(f'今日进度: {done_count}/{len(tasks)}')
            if done_count == len(tasks):
                print('今天的任务都完成啦！太棒了 🏆')
            return
    print(f'未找到编号为 {task_id} 的任务')


def cmd_stats(data):
    print('=== 最近 7 天完成统计 ===')
    today = date.today()
    total_done = 0
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        d_str = d.isoformat()
        tasks = data.get(d_str, [])
        done = sum(1 for t in tasks if t['done'])
        total = len(tasks)
        if total > 0:
            rate = int(done / total * 100)
        else:
            rate = 0
        bar = '█' * done + '░' * (total - done)
        label = '今天' if i == 0 else d.strftime('%m-%d')
        print(f'{label} {bar} {done}/{total} ({rate}%)')
        total_done += done
    print()
    print(f'7 天共完成: {total_done} 个任务')


def main():
    if len(sys.argv) < 2:
        print('用法:')
        print('  python tasks.py add <任务内容>       添加今日任务')
        print('  python tasks.py list [--all]         列出今日任务（--all显示所有未完成）')
        print('  python tasks.py done <编号>          标记任务完成')
        print('  python tasks.py stats                最近7天统计')
        sys.exit(1)

    cmd = sys.argv[1]
    data = load_data()

    if cmd == 'add':
        if len(sys.argv) < 3:
            print('请输入任务内容')
            sys.exit(1)
        content = sys.argv[2]
        cmd_add(data, content)
    elif cmd == 'list':
        show_all = '--all' in sys.argv
        cmd_list(data, show_all)
    elif cmd == 'done':
        if len(sys.argv) < 3:
            print('请输入任务编号')
            sys.exit(1)
        try:
            task_id = int(sys.argv[2])
        except ValueError:
            print('编号必须是数字')
            sys.exit(1)
        cmd_done(data, task_id)
    elif cmd == 'stats':
        cmd_stats(data)
    else:
        print(f'未知命令: {cmd}')
        sys.exit(1)


if __name__ == '__main__':
    main()
