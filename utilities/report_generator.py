from datetime import datetime
def make_report(history):
    lines=["VIGILANT - Operation History Report",f"Generated: {datetime.now().isoformat(timespec='seconds')}",""]
    for row in history:
        lines.append(f"ID: {row[0]} | Time: {row[1]} | Algorithm: {row[2]} | Operation: {row[3]}")
        lines.append(f"Input: {row[4]}")
        lines.append(f"Output: {row[5]}")
        lines.append("-"*60)
    return "\n".join(lines)
