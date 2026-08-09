import { useState, useEffect } from "react";
import { fetchTodos, createTodo, toggleTodo, updateTodo, deleteTodo } from "../api/todos";
import StatCard from "../components/StatCard";
import TodoCard from "../components/TodoCard";

export default function Dashboard() {
  const [todos, setTodos] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [title, setTitle] = useState("");

  useEffect(() => {
    fetchTodos()
      .then((data) => setTodos(data.todos))
      .catch(setError)
      .finally(() => setLoading(false));
  }, []);

  const total = todos.length;
  const completed = todos.filter((t) => t.completed).length;
  const pending = total - completed;
  const pct = total > 0 ? Math.round((completed / total) * 100) : 0;

  const recent = todos.slice(0, 5);

  const handleCreate = async (e) => {
    e.preventDefault();
    if (!title.trim()) return;
    try {
      const data = await createTodo({ title: title.trim() });
      setTodos((prev) => [data.todo, ...prev]);
      setTitle("");
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Dashboard</h2>

      {/* Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <StatCard
          icon={
            <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2" />
            </svg>
          }
          label="Total"
          value={total}
          color="blue"
        />
        <StatCard
          icon={
            <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
            </svg>
          }
          label="Completed"
          value={completed}
          color="green"
        />
        <StatCard
          icon={
            <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
          }
          label="Pending"
          value={pending}
          color="amber"
        />
        <StatCard
          icon={
            <svg className="w-6 h-6" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
          }
          label="Progress"
          value={`${pct}%`}
          color="purple"
        />
      </div>

      {/* Quick-add */}
      <form onSubmit={handleCreate} className="flex gap-2">
        <input
          type="text"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="Add a quick todo..."
          className="flex-1 px-4 py-2.5 rounded-xl border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-500"
        />
        <button
          type="submit"
          disabled={!title.trim()}
          className="px-5 py-2.5 rounded-xl cursor-pointer bg-blue-600 text-white font-medium hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          Add
        </button>
      </form>

      {/* Error state */}
      {error && (
        <div className="p-3 rounded-lg bg-red-50 dark:bg-red-900/30 text-red-700 dark:text-red-400 text-sm">
          {error}
        </div>
      )}

      {/* Loading state */}
      {loading && (
        <div className="text-center py-8 text-gray-400">
          <div className="animate-spin w-6 h-6 border-2 border-gray-300 border-t-blue-600 rounded-full mx-auto mb-2" />
          Loading...
        </div>
      )}

      {/* Recent todos */}
      {!loading && !error && (
        <section>
          <h3 className="text-lg font-semibold mb-3">
            Recent Todos {todos.length > 5 && <span className="text-sm font-normal text-gray-400">(latest 5)</span>}
          </h3>
          {recent.length === 0 ? (
            <div className="text-center py-8 text-gray-400 dark:text-gray-500">
              <p className="text-lg mb-1">No todos yet</p>
              <p className="text-sm">Create one above to get started!</p>
            </div>
          ) : (
            <div className="space-y-2">
              {recent.map((todo) => (
                <TodoCard
                  key={todo.id}
                  todo={todo}
                  onToggle={async (id) => {
                    const data = await toggleTodo(id);
                    setTodos((prev) => prev.map((t) => (t.id === id ? data.todo : t)));
                  }}
                  onUpdate={async (id, payload) => {
                    const data = await updateTodo(id, payload);
                    setTodos((prev) => prev.map((t) => (t.id === id ? data.todo : t)));
                  }}
                  onDelete={async (id) => {
                    await deleteTodo(id);
                    setTodos((prev) => prev.filter((t) => t.id !== id));
                  }}
                />
              ))}
            </div>
          )}
        </section>
      )}
    </div>
  );
}