import Modal from "./Modal";

export default function ConfirmDialog({
  open,
  title,
  body,
  confirmLabel = "Delete",
  busy = false,
  danger = true,
  onCancel,
  onConfirm,
}: {
  open: boolean;
  title: string;
  body: string;
  confirmLabel?: string;
  busy?: boolean;
  danger?: boolean;
  onCancel: () => void;
  onConfirm: () => void;
}) {
  if (!open) return null;
  return (
    <Modal open align="center" onClose={() => !busy && onCancel()}>
      <div className="bg-paper-3 rounded-xl border w-full max-w-md p-5 space-y-3" onClick={(e) => e.stopPropagation()}>
        <h2 className="text-lg font-semibold">{title}</h2>
        <p className="text-sm text-muted">{body}</p>
        <div className="flex justify-end gap-2 pt-1">
          <button type="button" className="border rounded-lg px-3 py-1.5 text-sm" disabled={busy} onClick={onCancel}>
            Cancel
          </button>
          <button
            type="button"
            disabled={busy}
            className={`rounded-lg px-3 py-1.5 text-sm text-accent-ink disabled:opacity-60 ${danger ? "bg-error" : "bg-accent"}`}
            onClick={onConfirm}
          >
            {busy ? "Working…" : confirmLabel}
          </button>
        </div>
      </div>
    </Modal>
  );
}
