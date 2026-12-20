import { type RefObject, useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Download, Check, Monitor } from "lucide-react";
import { EXPO_EASE } from "./MotionPrimitives";

interface FloatingDownloadPillProps {
  targetRef: RefObject<HTMLElement>;
}

export function FloatingDownloadPill({ targetRef }: FloatingDownloadPillProps) {
  const [inView, setInView] = useState(false);
  const [state, setState] = useState<"idle" | "downloading" | "done">("idle");

  useEffect(() => {
    const el = targetRef.current;
    if (!el) return;

    const observer = new IntersectionObserver(
      (entries) => {
        const entry = entries[0];
        setInView(Boolean(entry?.isIntersecting));
      },
      { threshold: 0.28 }
    );

    observer.observe(el);
    return () => observer.disconnect();
  }, [targetRef]);

  const handleDownload = () => {
    if (state !== "idle") return;
    setState("downloading");

    setTimeout(() => {
      const blob = new Blob(
        [
          "Zyrex AI Desktop Installer placeholder — replace href with your hosted ZyrexAI-Setup.exe URL.",
        ],
        { type: "application/octet-stream" }
      );
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "ZyrexAI-Setup.exe";
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);

      setState("done");
      setTimeout(() => setState("idle"), 3000);
    }, 900);
  };

  return (
    <AnimatePresence>
      {inView && (
        <motion.div
          initial={{ opacity: 0, y: 40, scale: 0.9 }}
          animate={{ opacity: 1, y: 0, scale: 1 }}
          exit={{ opacity: 0, y: 36, scale: 0.9 }}
          transition={{ duration: 0.5, ease: EXPO_EASE }}
          className="fixed bottom-7 left-1/2 z-40 w-[calc(100%-2rem)] max-w-md -translate-x-1/2"
        >
          <div className="group relative flex items-center justify-between gap-4 overflow-hidden rounded-full border border-[#24A17B]/50 bg-[#0D100F]/94 p-2 pl-4 text-[#F4F2E8] shadow-[0_22px_54px_-12px_rgba(14,77,58,0.75)] backdrop-blur-lg">
            {/* Animated subtle emerald sheen sweep */}
            <motion.div
              aria-hidden="true"
              initial={{ x: "-100%" }}
              animate={{ x: "200%" }}
              transition={{
                repeat: Infinity,
                repeatDelay: 3.5,
                duration: 2.2,
                ease: "easeInOut",
              }}
              className="pointer-events-none absolute inset-y-0 w-1/3 bg-gradient-to-r from-transparent via-[#24A17B]/18 to-transparent"
            />

            <div className="relative flex items-center gap-3">
              <span className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full border border-[#24A17B]/40 bg-[#0E4D3A]/60 text-[#24A17B]">
                <Monitor className="h-4 w-4" />
              </span>
              <div>
                <p className="font-display text-xs font-bold tracking-wide text-[#F4F2E8]">
                  Zyrex AI Desktop
                </p>
                <p className="font-mono text-[10px] text-[#24A17B]">
                  {state === "done"
                    ? "ZyrexAI-Setup.exe started"
                    : "Offline Windows app · .exe"}
                </p>
              </div>
            </div>

            <button
              type="button"
              onClick={handleDownload}
              aria-label="Download Zyrex AI for Windows (.exe)"
              className="relative inline-flex shrink-0 items-center gap-2 rounded-full bg-[#146B51] px-4 py-2 font-display text-[11px] font-bold uppercase tracking-[0.1em] text-[#F4F2E8] shadow-[0_0_20px_rgba(36,161,123,0.45)] transition-all hover:bg-[#1E8768] active:scale-95"
            >
              {state === "done" ? (
                <>
                  <Check className="h-3.5 w-3.5" />
                  <span>Saved</span>
                </>
              ) : state === "downloading" ? (
                <>
                  <motion.span
                    animate={{ rotate: 360 }}
                    transition={{
                      repeat: Infinity,
                      duration: 0.9,
                      ease: "linear",
                    }}
                    className="h-3.5 w-3.5 rounded-full border-2 border-[#F4F2E8]/30 border-t-[#F4F2E8]"
                  />
                  <span>Preparing</span>
                </>
              ) : (
                <>
                  <Download className="h-3.5 w-3.5" />
                  <span>Download</span>
                </>
              )}
            </button>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
