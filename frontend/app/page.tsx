"use client";

import {
  useCallback,
  useEffect,
  useRef,
  useState,
} from "react";

type ConnectionStatus =
  | "checking"
  | "connected"
  | "disconnected";

type Message = {
  id: string;
  role: "user" | "assistant";
  content: string;
  time: string;
};

type Activity = {
  id: string;
  message: string;
  time: string;
};

export default function Home() {

  const [connection, setConnection] =
    useState<ConnectionStatus>("checking");

  const [command, setCommand] = useState("");

  const [messages, setMessages] =
    useState<Message[]>([]);

  const [activities, setActivities] =
    useState<Activity[]>([]);

  const [thinking, setThinking] = useState(false);

  const [checking, setChecking] = useState(false);

  const [error, setError] = useState("");

  const [showActivity, setShowActivity] = useState(false);

  const messageEndRef = useRef<HTMLDivElement>(null);

  const requestInProgress = useRef(false);


  // ========================================
  // ACTIVITY LOGGER
  // ========================================

  const addActivity = useCallback((message: string) => {

    setActivities((previous) => [

      {
        id: crypto.randomUUID(),
        message,
        time: new Date().toLocaleTimeString(),
      },

      ...previous,

    ].slice(0, 50));

  }, []);


  // ========================================
  // BACKEND CONNECTION
  // ========================================

  const checkBackend = useCallback(async () => {

    setChecking(true);
    setConnection("checking");

    try {

      const apiUrl = process.env.NEXT_PUBLIC_API_URL;

      if (!apiUrl) {

        throw new Error("Backend URL is not configured.");

      }

      const response = await fetch(`${apiUrl}/health`, {

        cache: "no-store",

        signal: AbortSignal.timeout(5000),

      });

      if (!response.ok) {

        throw new Error("Backend request failed.");

      }

      const data = await response.json();

      if (data.status !== "healthy") {

        throw new Error("Unexpected backend status.");

      }

      setConnection("connected");

      addActivity("Backend connection verified.");

    } catch {

      setConnection("disconnected");

      addActivity("Backend connection failed.");

    } finally {

      setChecking(false);

    }

  }, [addActivity]);


  useEffect(() => {

    checkBackend();

  }, [checkBackend]);


  // ========================================
  // AUTOMATIC CHAT SCROLL
  // ========================================

  useEffect(() => {

    messageEndRef.current?.scrollIntoView({

      behavior: "smooth",

    });

  }, [messages, thinking]);


  // ========================================
  // SEND MESSAGE
  // ========================================

  const sendMessage = async () => {

    const text = command.trim();

    if (
      !text ||
      requestInProgress.current ||
      connection !== "connected"
    ) {

      return;

    }

    requestInProgress.current = true;

    setError("");

    const userMessage: Message = {

      id: crypto.randomUUID(),

      role: "user",

      content: text,

      time: new Date().toLocaleTimeString(),

    };

    setMessages((previous) => [

      ...previous,

      userMessage,

    ]);

    setCommand("");

    setThinking(true);

    addActivity("Chat request submitted.");

    try {

      const apiUrl = process.env.NEXT_PUBLIC_API_URL;

      if (!apiUrl) {

        throw new Error("Backend URL is not configured.");

      }

      const response = await fetch(`${apiUrl}/chat`, {

        method: "POST",

        headers: {

          "Content-Type": "application/json",

        },

        body: JSON.stringify({

          message: text,

          history: messages
           .slice(-20)
           .map((message)=>({
            role: message.role,
            content: message.content.slice(0, 5000),
           })),

        }),

        signal: AbortSignal.timeout(120000),

      });

      if (!response.ok) {

        const data = await response.json().catch(() => null);

        throw new Error(

          typeof data?.detail === "string"
            ? data.detail
            : `Request failed (${response.status}).`

        );

      }

      const data = await response.json();

      if (
        typeof data.response !== "string" ||
        !data.response.trim()
      ) {

        throw new Error("Charlie returned an empty response.");

      }

      const assistantMessage: Message = {

        id: crypto.randomUUID(),

        role: "assistant",

        content: data.response,

        time: new Date().toLocaleTimeString(),

      };

      setMessages((previous) => [

        ...previous,

        assistantMessage,

      ]);

      addActivity("AI response received successfully.");

    } catch (error) {

      const message =
        error instanceof Error
          ? error.message
          : "Unable to communicate with Charlie.";

      setError(message);

      setCommand(text);

      addActivity("Chat request failed.");

    } finally {

      setThinking(false);

      requestInProgress.current = false;

    }

  };


  // ========================================
  // NEW CONVERSATION
  // ========================================

  const newConversation = () => {

    if (requestInProgress.current) return;

    setMessages([]);

    setCommand("");

    setError("");

    addActivity("New conversation started.");

  };


  const connectionColor =
    connection === "connected"
      ? "bg-emerald-400"
      : connection === "checking"
      ? "bg-yellow-400"
      : "bg-red-400";


  const connectionText =
    connection === "connected"
      ? "Connected"
      : connection === "checking"
      ? "Connecting"
      : "Disconnected";


  // ========================================
  // DASHBOARD
  // ========================================

  return (

    <div className="flex h-screen w-full overflow-hidden bg-[#080c14]">

      {/* LEFT SIDEBAR */}

      <aside className="flex w-[210px] shrink-0 flex-col border-r border-slate-800 bg-[#0d1320]">

        <div className="flex items-center gap-3 border-b border-slate-800 p-5">

          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-sky-500/15 text-xl font-bold text-sky-400">

            C

          </div>

          <div>

            <h1 className="font-semibold tracking-wide text-white">

              CHARLIE

            </h1>

            <p className="text-xs text-slate-500">

              Personal AI Agent

            </p>

          </div>

        </div>


        <div className="flex flex-col gap-3 p-4">

          <button
            onClick={newConversation}
            disabled={thinking}
            className="rounded-lg border border-sky-500/30 bg-sky-500/10 px-4 py-3 text-left text-sm text-sky-400 hover:bg-sky-500/20 disabled:opacity-40"
          >

            + New Conversation

          </button>

          <div className="mt-5 text-xs font-semibold tracking-widest text-slate-500">

            WORKSPACE

          </div>

          <button className="rounded-lg bg-slate-800/70 px-4 py-3 text-left text-sm text-white">

            ◈ Dashboard

          </button>

          {[
            "Conversations",
            "Automations",
            "Tools",
            "Settings",
          ].map((item) => (

            <button
              key={item}
              disabled
              className="rounded-lg px-4 py-3 text-left text-sm text-slate-600"
            >

              {item}

            </button>

          ))}

        </div>


        <div className="mt-auto border-t border-slate-800 p-5">

          <div className="flex items-center gap-2">

            <span
              className={`h-2.5 w-2.5 rounded-full ${connectionColor}`}
            />

            <span className="text-sm text-slate-300">

              {connectionText}

            </span>

          </div>

          <p className="mt-3 text-xs text-slate-600">

            Agent Charlie v0.1.0

          </p>

        </div>

      </aside>


      {/* CENTRAL WORKSPACE */}

      <main className="flex min-w-0 flex-1 flex-col">

        {/* HEADER */}

        <header className="flex h-[70px] shrink-0 items-center justify-between border-b border-slate-800 px-6">

          <div>

            <h2 className="text-lg font-semibold text-white">

              Agent Charlie

            </h2>

            <p className="text-xs text-slate-500">

              {thinking
                ? "Processing your request..."
                : "Autonomous AI Assistant"}

            </p>

          </div>

          <div className="flex items-center gap-3">

            <button
              onClick={() => setShowActivity(!showActivity)}
              className="rounded-lg border border-slate-700 px-3 py-2 text-xs text-slate-300 hover:bg-slate-800"
            >

              Activity

            </button>

            <div className="flex items-center gap-2 rounded-full border border-slate-800 bg-slate-900 px-4 py-2">

              <span
                className={`h-2 w-2 rounded-full ${
                  thinking
                    ? "animate-pulse bg-sky-400"
                    : connectionColor
                }`}
              />

              <span className="text-xs text-slate-300">

                {thinking ? "Thinking" : connectionText}

              </span>

            </div>

          </div>

        </header>


        {/* CHAT AREA */}

        <section className="min-h-0 flex-1 overflow-y-auto">

          {messages.length === 0 ? (

            <div className="flex min-h-full flex-col items-center justify-center px-6 py-8">

              <div className="charlie-orb mb-6 shrink-0" />

              <p className="mb-3 text-xs tracking-[0.4em] text-sky-400">

                YOUR PERSONAL AI

              </p>

              <h1 className="text-center text-3xl font-semibold text-white">

                Hello, I&apos;m Charlie.

              </h1>

              <p className="mt-4 max-w-lg text-center text-sm leading-7 text-slate-400">

                Your personal assistant for intelligent
                conversations, desktop automation and
                browser-based tasks.

              </p>


              <div className="mt-7 grid w-full max-w-xl grid-cols-2 gap-3">

                {[
                  {
                    title: "AI Assistant",
                    example: "Explain machine learning",
                  },
                  {
                    title: "Programming",
                    example: "Explain Python decorators",
                  },
                  {
                    title: "Desktop Automation — Coming Soon",
                    example: "Open Calculator",
                    disabled: true,
                  },
                  {
                    title: "Browser Automation — Coming Soon",
                    example: "Open Brave and search for AI news",
                    disabled: true,
                  },
                ].map((item) => (

                  <button
                    key={item.title}
                    disabled={item.disabled}
                    onClick={() => setCommand(item.example)}
                    className="rounded-xl border border-slate-800 bg-[#0d1320] p-4 text-left hover:border-sky-500/50 disabled:opacity-50"
                  >

                    <h3 className="text-sm font-medium text-slate-200">

                      {item.title}

                    </h3>

                    <p className="mt-2 text-xs leading-5 text-slate-500">

                      {item.example}

                    </p>

                  </button>

                ))}

              </div>

            </div>

          ) : (

            <div className="mx-auto flex max-w-3xl flex-col gap-6 px-6 py-8">

              {messages.map((message) => (

                <div
                  key={message.id}
                  className={`flex gap-3 ${
                    message.role === "user"
                      ? "justify-end"
                      : "justify-start"
                  }`}
                >

                  {message.role === "assistant" && (

                    <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-sky-500/15 font-bold text-sky-400">

                      C

                    </div>

                  )}

                  <div
                    className={`min-w-0 max-w-[85%] rounded-2xl px-5 py-4 ${
                      message.role === "user"
                        ? "border border-sky-500/20 bg-sky-950/50"
                        : "border border-slate-800 bg-[#0d1320]"
                    }`}
                  >

                    <p className="mb-2 text-xs font-semibold text-sky-400">

                      {message.role === "user"
                        ? "You"
                        : "Charlie"}

                    </p>

                    <div className="whitespace-pre-wrap break-words text-sm leading-7 text-slate-200">

                      {message.content}

                    </div>

                    <p className="mt-3 text-[10px] text-slate-500">

                      {message.time}

                    </p>

                  </div>

                </div>

              ))}


              {thinking && (

                <div className="flex items-center gap-3">

                  <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-sky-500/15 font-bold text-sky-400">

                    C

                  </div>

                  <div className="flex items-center gap-2 rounded-xl border border-slate-800 bg-[#0d1320] px-5 py-4">

                    {[0, 1, 2].map((index) => (

                      <span
                        key={index}
                        style={{
                          animationDelay: `${index * 150}ms`,
                        }}
                        className="h-2 w-2 animate-bounce rounded-full bg-sky-400"
                      />

                    ))}

                    <span className="ml-2 text-xs text-slate-400">

                      Charlie is thinking...

                    </span>

                  </div>

                </div>

              )}

              <div ref={messageEndRef} />

            </div>

          )}

        </section>


        {/* COMMAND INPUT */}

        <footer className="shrink-0 px-6 pb-5 pt-3">

          {error && (

            <div
              role="alert"
              className="mx-auto mb-3 max-w-3xl rounded-lg border border-red-500/20 bg-red-500/10 p-3 text-xs text-red-400"
            >

              {error}

            </div>

          )}

          <div className="mx-auto max-w-3xl rounded-2xl border border-slate-700 bg-[#0d1320] p-3 focus-within:border-sky-500/60">

            <textarea
              value={command}
              disabled={thinking}
              maxLength={20000}
              onChange={(event) =>
                setCommand(event.target.value)
              }
              onKeyDown={(event) => {

                if (
                  event.key === "Enter" &&
                  !event.shiftKey &&
                  !event.nativeEvent.isComposing
                ) {

                  event.preventDefault();

                  void sendMessage();

                }

              }}
              placeholder="Ask Charlie anything..."
              rows={2}
              className="w-full resize-none bg-transparent px-3 py-2 text-sm text-white outline-none placeholder:text-slate-500"
            />

            <div className="flex items-center justify-between px-2">

              <div className="flex items-center gap-3">

                <button
                  disabled
                  title="Voice integration coming soon"
                  className="rounded-lg bg-slate-800 px-3 py-2 text-slate-500"
                >

                  🎙

                </button>

                <span className="text-xs text-slate-500">

                  Voice not connected

                </span>

              </div>

              <button
                onClick={sendMessage}
                disabled={
                  !command.trim() ||
                  thinking ||
                  connection !== "connected"
                }
                className="rounded-lg bg-sky-600 px-5 py-2 text-sm font-medium text-white hover:bg-sky-500 disabled:opacity-40"
              >

                {thinking ? "Thinking..." : "Send ↑"}

              </button>

            </div>

          </div>

          <p className="mt-3 text-center text-xs text-slate-600">

            Agent Charlie · Personal AI Desktop Assistant

          </p>

        </footer>

      </main>


      {/* RIGHT ACTIVITY PANEL */}

      {showActivity && (

        <aside className="flex w-[260px] shrink-0 flex-col border-l border-slate-800 bg-[#0d1320]">

          <div className="flex h-[70px] items-center justify-between border-b border-slate-800 px-5">

            <h2 className="font-semibold text-slate-200">

              Agent Activity

            </h2>

            <button
              onClick={() => setShowActivity(false)}
              className="text-slate-400 hover:text-white"
            >

              ×

            </button>

          </div>

          <div className="border-b border-slate-800 p-5">

            <p className="mb-4 text-xs tracking-widest text-slate-500">

              SYSTEM STATUS

            </p>

            <div className="space-y-4 text-sm">

              <div className="flex justify-between">

                <span className="text-slate-400">

                  Frontend

                </span>

                <span className="text-emerald-400">

                  Online

                </span>

              </div>

              <div className="flex justify-between">

                <span className="text-slate-400">

                  Backend

                </span>

                <span className="text-slate-300">

                  {connectionText}

                </span>

              </div>

              <div className="flex justify-between">

                <span className="text-slate-400">

                  Chat Engine

                </span>

                <span className="text-slate-300">

                  {thinking ? "Processing" : "Idle"}

                </span>

              </div>

              {[
                "Voice Engine",
                "Browser Engine",
                "Desktop Engine",
              ].map((engine) => (

                <div
                  key={engine}
                  className="flex justify-between"
                >

                  <span className="text-slate-400">

                    {engine}

                  </span>

                  <span className="text-xs text-slate-500">

                    Not linked

                  </span>

                </div>

              ))}

            </div>

            <button
              onClick={checkBackend}
              disabled={checking}
              className="mt-5 w-full rounded-lg border border-slate-700 px-3 py-2 text-xs text-slate-300 hover:bg-slate-800"
            >

              {checking
                ? "Checking..."
                : "Refresh Connection"}

            </button>

          </div>


          <div className="flex-1 overflow-y-auto p-5">

            <p className="mb-5 text-xs tracking-widest text-slate-500">

              RECENT ACTIVITY

            </p>

            <div className="space-y-5">

              {activities.map((activity) => (

                <div
                  key={activity.id}
                  className="border-l border-sky-500/40 pl-3"
                >

                  <p className="text-xs leading-5 text-slate-300">

                    {activity.message}

                  </p>

                  <p className="mt-1 text-[10px] text-slate-600">

                    {activity.time}

                  </p>

                </div>

              ))}

            </div>

          </div>

        </aside>

      )}

    </div>

  );

}