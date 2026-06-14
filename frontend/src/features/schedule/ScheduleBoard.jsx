import { AlertTriangle, CalendarPlus, CheckCircle, Trash2 } from "lucide-react";
import { useState } from "react";
import { SectionHeader } from "../../components/SectionHeader";

export function ScheduleBoard({
  classes,
  courses,
  schedule,
  conflicts,
  lastResult,
  onGenerate,
  onClear,
}) {
  const [classId, setClassId] = useState("");
  const [days, setDays] = useState(8);

  async function submit(event) {
    event.preventDefault();
    await onGenerate({ class_id: classId || undefined, days });
  }

  async function handleClear() {
    if (!confirm("确认清空当前选中班级的课表和冲突记录吗？")) return;
    await onClear({ class_id: classId || undefined });
  }

  const totalScheduleCount = schedule?.length || 0;
  const totalConflictCount = conflicts?.length || 0;

  const hasLastResult = lastResult && lastResult.generated !== undefined;

  return (
    <section className="module">
      <form className="toolbar-panel" onSubmit={submit}>
        <label>
          排课班级
          <select value={classId} onChange={(event) => setClassId(event.target.value)}>
            <option value="">全部班级</option>
            {classes.map((item) => (
              <option key={item.id} value={item.id}>
                {item.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          生成课次数
          <input
            min="1"
            max="30"
            type="number"
            value={days}
            onChange={(event) => setDays(Number(event.target.value))}
          />
        </label>
        <div className="button-group">
          <button className="primary-action" type="submit">
            <CalendarPlus size={18} />
            自动生成课程表
          </button>
          <button
            className="secondary-action"
            type="button"
            onClick={handleClear}
            title="清空课表"
          >
            <Trash2 size={18} />
            清空课表
          </button>
        </div>
      </form>

      {hasLastResult && (
        <div className="result-panel">
          <div className="result-panel-title">本次排课结果</div>
          <div className="summary-bar">
            <div className="summary-item success">
              <CheckCircle size={20} />
              <span>
                成功排课 <strong>{lastResult.generated}</strong> 条
              </span>
            </div>
            <div className={`summary-item ${lastResult.conflicts > 0 ? "warning" : ""}`}>
              <AlertTriangle size={20} />
              <span>
                冲突跳过 <strong>{lastResult.conflicts}</strong> 条
              </span>
            </div>
            <div className="summary-item total">
              <span>
                清空旧课 <strong>{lastResult.cleared}</strong> 条
              </span>
            </div>
          </div>
        </div>
      )}

      {conflicts && conflicts.length > 0 && (
        <div className="table-panel">
          <SectionHeader
            eyebrow="Conflicts"
            title={`全部冲突记录（共 ${conflicts.length} 条）`}
          />
          <div className="conflict-list">
            {conflicts.map((item, idx) => (
              <div key={idx} className="conflict-card">
                <div className="conflict-header">
                  <AlertTriangle size={18} />
                  <strong>
                    {item.class_name} · {item.course_title}
                  </strong>
                </div>
                <div className="conflict-time">
                  <span className="time-tag">{item.date}</span>
                  <span className="time-tag">{item.time}</span>
                </div>
                <ul className="conflict-reasons">
                  {item.reasons.map((reason, rIdx) => (
                    <li key={rIdx}>{reason}</li>
                  ))}
                </ul>
                <div className="conflict-meta">
                  <small>教师：{item.teacher}</small>
                  <small>教室：{item.room}</small>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="table-panel">
        <SectionHeader eyebrow="Schedule" title={`全部课程表（共 ${schedule.length} 条）`} />
        {schedule.length === 0 ? (
          <div className="empty-state">
            <CalendarPlus size={32} />
            <p>暂无课表，请点击上方「自动生成课程表」开始排课</p>
          </div>
        ) : (
          <div className="schedule-grid">
            {schedule.map((session) => (
              <article className="schedule-card" key={session.id}>
                <div className="schedule-card-header">
                  <span className="schedule-date">{session.date}</span>
                  <span className="schedule-time">{session.time}</span>
                </div>
                <h3>{session.course_title}</h3>
                <p>{session.class_name}</p>
                <div>
                  <small>{session.room}</small>
                  <small>{session.teacher}</small>
                </div>
              </article>
            ))}
          </div>
        )}
      </div>

      <div className="table-panel">
        <SectionHeader eyebrow="Courses" title="课程库" />
        <div className="course-tags">
          {courses.map((course) => (
            <span key={course.id}>
              {course.title} · {course.duration}课时 · {course.category}
            </span>
          ))}
        </div>
      </div>
    </section>
  );
}
