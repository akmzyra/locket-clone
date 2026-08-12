<script>
  import { onMount } from "svelte";
  import { route, token, currentUser, navigate } from "./lib/stores.js";
  import { api } from "./lib/api.js";
  import Nav from "./lib/Nav.svelte";
  import Login from "./routes/Login.svelte";
  import Register from "./routes/Register.svelte";
  import Feed from "./routes/Feed.svelte";
  import Upload from "./routes/Upload.svelte";
  import Friends from "./routes/Friends.svelte";

  const publicRoutes = ["/login", "/register"];
  let ready = false;

  onMount(async () => {
    if ($token) {
      try {
        currentUser.set(await api.me());
      } catch {
        token.set(null);
      }
    }
    if (!$token && !publicRoutes.includes($route)) navigate("/login");
    if ($token && publicRoutes.includes($route)) navigate("/feed");
    ready = true;
  });

  $: if (ready && !$token && !publicRoutes.includes($route)) navigate("/login");

  function logout() {
    token.set(null);
    currentUser.set(null);
    navigate("/login");
  }
</script>

{#if ready}
  {#if $token && !publicRoutes.includes($route)}
    <div class="app-shell">
      <button class="logout" on:click={logout}>Sign out</button>
      <div class="content">
        {#if $route === "/upload"}
          <Upload />
        {:else if $route === "/friends"}
          <Friends />
        {:else}
          <Feed />
        {/if}
      </div>
      <Nav />
    </div>
  {:else if $route === "/register"}
    <Register />
  {:else}
    <Login />
  {/if}
{/if}

<style>
  .app-shell {
    display: flex;
    flex-direction: column;
    min-height: 100vh;
  }
  .content {
    flex: 1;
    display: flex;
    flex-direction: column;
  }
  .logout {
    align-self: flex-end;
    background: transparent;
    color: var(--ink);
    opacity: 0.5;
    font-size: 12px;
    font-weight: 500;
    padding: 10px 16px 0;
  }
  .logout:hover {
    opacity: 1;
  }
</style>
