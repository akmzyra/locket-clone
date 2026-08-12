<script>
  import { route, navigate } from "./stores.js";

  const items = [
    { path: "/feed", label: "Feed" },
    { path: "/upload", label: "Send" },
    { path: "/friends", label: "Friends" },
  ];
</script>

<nav>
  {#each items as item}
    <button
      class:active={$route === item.path}
      on:click={() => navigate(item.path)}
    >
      {item.label}
    </button>
  {/each}
</nav>

<style>
  nav {
    position: sticky;
    bottom: 0;
    display: flex;
    justify-content: space-around;
    background: #fff;
    border-top: 1px solid var(--muted);
    padding: 10px 0 calc(10px + env(safe-area-inset-bottom));
  }

  button {
    background: transparent;
    color: var(--ink);
    opacity: 0.55;
    font-weight: 600;
    font-size: 14px;
    padding: 8px 18px;
    border-radius: 999px;
  }

  button.active {
    opacity: 1;
    background: var(--coral-dim);
    color: var(--coral);
  }
</style>
