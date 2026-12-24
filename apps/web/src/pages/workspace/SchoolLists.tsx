import { useRef, useState } from "react";
import { api } from "../../api";
import { useToast } from "../../ui/Toast";
import NeedTemplate, { yearHasTemplate } from "../../ui/NeedTemplate";
import { Field, inputClass } from "../../ui/SearchSelect";
import { DataList, DataPill, DataRow } from "../../ui/DataRow";
import ErrorBanner from "../../ui/ErrorBanner";
import { shortFromClassSection, shortFromName } from "../../ui/shortName";
import { plainNameError } from "../../ui/plainName";
import { plainNameInputProps } from "../../ui/plainNameInput";
import ConfirmDialog from "../../ui/ConfirmDialog";

function TeacherEditor({
  teacher,
  teachers,
  saving,
  onSave,
}: {
  teacher: any;
  teachers: any[];
  saving: boolean;
  onSave: (body: { name: string; short_name: string; department: string; is_active: boolean }) => Promise<void>;
}) {
  const [name, setName] = useState(teacher.name || "");
  const [short, setShort] = useState(teacher.short_name || "");
  const [shortTouched, setShortTouched] = useState(Boolean(teacher.short_name));
  const [department, setDepartment] = useState(teacher.department || "");
  const [active, setActive] = useState(teacher.is_active !== false);

  return (
    <form
      className="grid grid-cols-[minmax(0,1fr)_7rem_minmax(0,1fr)_8rem_auto] gap-2 items-end"
      onSubmit={(e) => {
        e.preventDefault();
        const nameErr = plainNameError(name, "Teacher name");
        if (nameErr) return;
        onSave({ name, short_name: short, department, is_active: active });
      }}
    >
      <Field label="Teacher">
        <input
          className={`${inputClass} h-10`}
          value={name}
          {...plainNameInputProps(name, (next) => {
            setName(next);
            if (!shortTouched) setShort(shortFromName(next, teachers.map((row: any) => row.short_name)));
          }, { upper: true })}
          required
        />
      </Field>
      <Field label="Short">
        <input
          className={`${inputClass} h-10`}
          value={short}
          maxLength={16}
          onChange={(e) => {
            setShortTouched(true);
            setShort(e.target.value.toUpperCase());
          }}
        />
      </Field>
      <Field label="Department">
        <input className={`${inputClass} h-10`} value={department} {...plainNameInputProps(department, setDepartment, { upper: true })} />
      </Field>
      <Field label="Status">
        <select className={`${inputClass} h-10`} value={active ? "active" : "inactive"} onChange={(e) => setActive(e.target.value === "active")}>
          <option value="active">Active</option>
          <option value="inactive">Inactive</option>
        </select>
      </Field>
      <button disabled={saving} className="h-10 px-3 bg-accent text-accent-ink rounded-lg text-sm disabled:opacity-55">
        Save
      </button>
    </form>
  );
}

function ClassEditor({
  section,
  teachers,
  sections,
  saving,
  onSave,
}: {
  section: any;
  teachers: any[];
  sections: any[];
  saving: boolean;
  onSave: (body: { class_name: string; section_name: string; short_name: string; class_teacher_id: string | null; is_active: boolean }) => Promise<void>;
}) {
  const [className, setClassName] = useState(section.class_name || "");
  const [sectionName, setSectionName] = useState(section.section_name || "");
  const [short, setShort] = useState(section.short_name || "");
  const [shortTouched, setShortTouched] = useState(Boolean(section.short_name));
  const [classTeacherId, setClassTeacherId] = useState(section.class_teacher_id || "");
  const [active, setActive] = useState(section.is_active !== false);

  function fillShort(nextClass: string, nextSection: string) {
    if (shortTouched) return;
    setShort(shortFromClassSection(nextClass, nextSection, sections.map((row: any) => row.short_name)));
  }

  return (
    <form
      className="grid grid-cols-[minmax(0,1fr)_5rem_6rem] gap-2 items-end"
      onSubmit={(e) => {
        e.preventDefault();
        const nameErr = plainNameError(className, "Class name");
        if (nameErr) return;
        if (sectionName.trim()) {
          const sectionErr = plainNameError(sectionName, "Section name");
          if (sectionErr) return;
        }
        onSave({
          class_name: className,
          section_name: sectionName,
          short_name: short,
          class_teacher_id: classTeacherId || null,
          is_active: active,
        });
      }}
    >
      <Field label="Class">
        <input
          className={`${inputClass} h-10`}
          value={className}
          {...plainNameInputProps(className, (next) => {
            setClassName(next);
            fillShort(next, sectionName);
          }, { upper: true })}
          required
        />
      </Field>
      <Field label="Section">
        <input
          className={`${inputClass} h-10`}
          value={sectionName}
          {...plainNameInputProps(sectionName, (next) => {
            setSectionName(next);
            fillShort(className, next);
          }, { upper: true })}
        />
      </Field>
      <Field label="Short">
        <input
          className={`${inputClass} h-10`}
          value={short}
          maxLength={16}
          onChange={(e) => {
            setShortTouched(true);
            setShort(e.target.value.toUpperCase());
          }}
        />
      </Field>
      <div className="col-span-2 min-w-0">
        <Field label="Class teacher">
          <select className={`${inputClass} h-10`} value={classTeacherId} onChange={(e) => setClassTeacherId(e.target.value)}>
            <option value="">None</option>
            {teachers.filter((t: any) => t.is_active !== false || t.id === classTeacherId).map((t: any) => (
              <option key={t.id} value={t.id}>{t.name}</option>
            ))}
          </select>
        </Field>
      </div>
      <Field label="Status">
        <select className={`${inputClass} h-10`} value={active ? "active" : "inactive"} onChange={(e) => setActive(e.target.value === "active")}>
          <option value="active">Active</option>
          <option value="inactive">Inactive</option>
        </select>
      </Field>
      <button disabled={saving} className="h-10 px-3 bg-accent text-accent-ink rounded-lg text-sm disabled:opacity-55">
        Save
      </button>
    </form>
  );
}

export default function SchoolLists({
  catalog,
  yearId,
  part,
  onChanged,
}: {
  catalog: any;
  yearId: string;
  part: "teachers" | "classes";
  onChanged: () => Promise<void> | void;
}) {
  const toast = useToast();
  const [teacherName, setTeacherName] = useState("");
  const [teacherShort, setTeacherShort] = useState("");
  const [teacherShortTouched, setTeacherShortTouched] = useState(false);
  const [department, setDepartment] = useState("");
  const [teacherActive, setTeacherActive] = useState(true);
  const [className, setClassName] = useState("");
  const [sectionName, setSectionName] = useState("");
  const [classShort, setClassShort] = useState("");
  const [classShortTouched, setClassShortTouched] = useState(false);
  const [classTeacherId, setClassTeacherId] = useState("");
  const [error, setError] = useState("");
  const [saving, setSaving] = useState("");
  const [openTeacherId, setOpenTeacherId] = useState("");
  const [openClassId, setOpenClassId] = useState("");
  const [pendingDelete, setPendingDelete] = useState<{ kind: "teacher" | "class"; id: string; name: string } | null>(null);
  const [deleting, setDeleting] = useState(false);
  const classInputRef = useRef<HTMLInputElement>(null);
  const teachers = catalog?.teachers || [];
  const years = catalog?.academic_years || [];
  const sections = (catalog?.sections || []).filter((s: any) => !yearId || s.academic_year_id === yearId);

  function fillClassShort(nextClass: string, nextSection: string) {
    if (classShortTouched) return;
    setClassShort(shortFromClassSection(nextClass, nextSection, sections.map((s: any) => s.short_name)));
  }

  async function submit(kind: string, path: string, body: unknown, clear: () => void, message: string) {
    setError("");
    setSaving(kind);
    try {
      await api(path, { method: "POST", body: JSON.stringify(body) });
      clear();
      await onChanged();
      toast(message);
      if (kind === "class") classInputRef.current?.focus();
    } catch (err: any) {
      setError(err.message);
    } finally {
      setSaving("");
    }
  }

  async function confirmDelete() {
    if (!pendingDelete) return;
    setError("");
    setDeleting(true);
    try {
      if (pendingDelete.kind === "teacher") {
        await api(`/v1/teachers/${pendingDelete.id}`, { method: "DELETE" });
        if (openTeacherId === pendingDelete.id) setOpenTeacherId("");
        await onChanged();
        toast(`Removed teacher “${pendingDelete.name}”.`);
      } else {
        await api(`/v1/sections/${pendingDelete.id}`, { method: "DELETE" });
        if (openClassId === pendingDelete.id) setOpenClassId("");
        await onChanged();
        toast(`Removed class “${pendingDelete.name}”.`);
      }
      setPendingDelete(null);
    } catch (err: any) {
      setError(err.message);
      setPendingDelete(null);
    } finally {
      setDeleting(false);
    }
  }

  const deleteDialog = (
    <ConfirmDialog
      open={!!pendingDelete}
      title={pendingDelete?.kind === "class" ? "Delete class" : "Delete teacher"}
      body={
        pendingDelete?.kind === "class"
          ? `Delete class “${pendingDelete?.name}”? Lessons that use this class must be removed first.`
          : `Delete teacher “${pendingDelete?.name}”? This cannot be undone if the teacher is unused.`
      }
      busy={deleting}
      onCancel={() => !deleting && setPendingDelete(null)}
      onConfirm={confirmDelete}
    />
  );

  if (part === "teachers") {
    return (
      <section className="bg-paper-3 border rounded-xl p-4">
        <h2 className="font-semibold">Teachers</h2>
        <p className="text-xs text-muted mt-1 mb-3">Teachers are stored in the open timetable file.</p>
        <ErrorBanner className="mb-3" message={error} onClear={() => setError("")} />
        <form
          onSubmit={(e) => {
            e.preventDefault();
            const nameErr = plainNameError(teacherName, "Teacher name");
            if (nameErr) {
              setError(nameErr);
              return;
            }
            submit("teacher", "/v1/teachers", { name: teacherName, department, short_name: teacherShort, is_active: teacherActive }, () => {
              setTeacherName("");
              setTeacherShort("");
              setTeacherShortTouched(false);
              setDepartment("");
              setTeacherActive(true);
            }, `Added teacher “${teacherName.trim()}”.`);
          }}
          className="grid grid-cols-[minmax(0,1fr)_7rem_minmax(0,1fr)_8rem_auto] gap-2 items-end"
        >
          <div className="min-w-0">
            <Field label="Teacher">
              <input
                className={`${inputClass} h-10`}
                value={teacherName}
                placeholder="Teacher name"
                {...plainNameInputProps(teacherName, (name) => {
                  setTeacherName(name);
                  if (!teacherShortTouched) setTeacherShort(shortFromName(name, teachers.map((t: any) => t.short_name)));
                }, { upper: true })}
                required
              />
            </Field>
          </div>
          <div className="min-w-0">
            <Field label="Short">
              <input
                className={`${inputClass} h-10`}
                value={teacherShort}
                placeholder="Short"
                maxLength={16}
                onChange={(e) => {
                  setTeacherShortTouched(true);
                  setTeacherShort(e.target.value.toUpperCase());
                }}
              />
            </Field>
          </div>
          <div className="min-w-0">
            <Field label="Department">
              <input className={`${inputClass} h-10`} value={department} placeholder="Optional" {...plainNameInputProps(department, setDepartment, { upper: true })} />
            </Field>
          </div>
          <div className="min-w-0">
            <Field label="Status">
              <select className={`${inputClass} h-10`} value={teacherActive ? "active" : "inactive"} onChange={(e) => setTeacherActive(e.target.value === "active")}>
                <option value="active">Active</option>
                <option value="inactive">Inactive</option>
              </select>
            </Field>
          </div>
          <button disabled={saving === "teacher"} className="h-10 px-3 bg-accent text-accent-ink rounded-lg text-sm disabled:opacity-55">
            Add teacher
          </button>
        </form>
        <DataList>
          {teachers.map((t: any) => (
            <DataRow
              key={t.id}
              name={t.name}
              short={t.short_name}
              deleteLabel="Delete teacher"
              badge={
                <>
                  {t.department ? <DataPill>{t.department}</DataPill> : null}
                  {t.is_active === false ? <DataPill>Inactive</DataPill> : null}
                </>
              }
              open={openTeacherId === t.id}
              onToggle={() => setOpenTeacherId((id) => (id === t.id ? "" : t.id))}
              editor={
                <TeacherEditor
                  teacher={t}
                  teachers={teachers}
                  saving={saving === t.id}
                  onSave={async (body) => {
                    setError("");
                    setSaving(t.id);
                    try {
                      await api(`/v1/teachers/${t.id}`, { method: "PATCH", body: JSON.stringify(body) });
                      await onChanged();
                      toast(`Saved teacher “${body.name || t.name}”.`);
                    } catch (err: any) {
                      setError(err.message);
                    } finally {
                      setSaving("");
                    }
                  }}
                />
              }
              onDelete={() => setPendingDelete({ kind: "teacher", id: t.id, name: t.name })}
            />
          ))}
        </DataList>
        {deleteDialog}
      </section>
    );
  }

  if (!yearHasTemplate(catalog?.timetables, yearId)) return <NeedTemplate what="Classes" />;

  return (
    <section className="bg-paper-3 border rounded-xl p-4">
      <h2 className="font-semibold">Class section</h2>
      <p className="text-xs text-muted mt-1 mb-3">
        Classes use the academic year selected in the sidebar. Add a year from the box at the top of this page.
      </p>
      <ErrorBanner className="mb-3" message={error} onClear={() => setError("")} />
      <form
        onSubmit={(e) => {
          e.preventDefault();
          const nameErr = plainNameError(className, "Class name");
          if (nameErr) {
            setError(nameErr);
            return;
          }
          if (sectionName.trim()) {
            const sectionErr = plainNameError(sectionName, "Section name");
            if (sectionErr) {
              setError(sectionErr);
              return;
            }
          }
          submit(
            "class",
            "/v1/sections",
            {
              class_name: className,
              section_name: sectionName,
              academic_year_id: yearId,
              class_teacher_id: classTeacherId || null,
              short_name: classShort,
            },
            () => {
              setClassName("");
              setSectionName("");
              setClassShort("");
              setClassShortTouched(false);
              setClassTeacherId("");
            },
            `Added class “${[className.trim(), sectionName.trim()].filter(Boolean).join(" ")}”.`
          );
        }}
        className="grid grid-cols-[minmax(0,1fr)_6rem_7rem_minmax(0,1fr)_auto] gap-2 items-end"
      >
        <div className="min-w-0">
          <Field label="Class">
            <input
              ref={classInputRef}
              className={`${inputClass} h-10`}
              value={className}
              placeholder="Grade 1"
              {...plainNameInputProps(className, (name) => {
                setClassName(name);
                fillClassShort(name, sectionName);
              }, { upper: true })}
              required
            />
          </Field>
        </div>
        <div className="min-w-0">
          <Field label="Section">
            <input
              className={`${inputClass} h-10`}
              value={sectionName}
              placeholder="A"
              {...plainNameInputProps(sectionName, (name) => {
                setSectionName(name);
                fillClassShort(className, name);
              }, { upper: true })}
            />
          </Field>
        </div>
        <div className="min-w-0">
          <Field label="Short">
            <input
              className={`${inputClass} h-10`}
              value={classShort}
              placeholder="Short"
              maxLength={16}
              onChange={(e) => {
                setClassShortTouched(true);
                setClassShort(e.target.value.toUpperCase());
              }}
            />
          </Field>
        </div>
        <div className="min-w-0">
          <Field label="Class teacher">
            <select className={`${inputClass} h-10`} value={classTeacherId} onChange={(e) => setClassTeacherId(e.target.value)}>
              <option value="">None</option>
              {teachers.filter((t: any) => t.is_active !== false).map((t: any) => (
                <option key={t.id} value={t.id}>{t.name}</option>
              ))}
            </select>
          </Field>
        </div>
        <button disabled={saving === "class" || !yearId} className="h-10 px-3 bg-accent text-accent-ink rounded-lg text-sm disabled:opacity-55">
          Add class
        </button>
        {!yearId && <p className="text-xs text-muted">Add an academic year first.</p>}
      </form>
      <DataList>
        {sections.map((s: any) => (
          <DataRow
            key={s.id}
            name={s.name}
            short={s.short_name}
            badge={
              <>
                {s.class_teacher_name ? <DataPill>{s.class_teacher_name}</DataPill> : null}
                {s.is_active === false ? <DataPill>Inactive</DataPill> : null}
              </>
            }
            open={openClassId === s.id}
            onToggle={() => setOpenClassId((id) => (id === s.id ? "" : s.id))}
            editor={
              <ClassEditor
                section={s}
                teachers={teachers}
                sections={sections}
                saving={saving === s.id}
                onSave={async (body) => {
                  setError("");
                  setSaving(s.id);
                  try {
                    await api(`/v1/sections/${s.id}`, { method: "PATCH", body: JSON.stringify(body) });
                    await onChanged();
                    toast(`Saved class “${[body.class_name, body.section_name].filter(Boolean).join(" ") || s.name}”.`);
                  } catch (err: any) {
                    setError(err.message);
                  } finally {
                    setSaving("");
                  }
                }}
              />
            }
            deleteLabel="Delete class"
            onDelete={() => setPendingDelete({ kind: "class", id: s.id, name: s.name })}
          />
        ))}
      </DataList>
        {deleteDialog}
    </section>
  );
}
