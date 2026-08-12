<script>
  import { onMount } from "svelte";
  import { api, ApiError } from "../lib/api.js";

  let friends = [];
  let incoming = [];
  let usernameToAdd = "";
  let message = "";
  let error = "";

  async function load() {
    friends = await api.friends();
    incoming = await api.incomingRequests();
  }

  onMount(load);

  async function addFriend() {
    error = "";
    message = "";
    if (!usernameToAdd.trim()) return;
    try {
      await api.sendFriendRequest(usernameToAdd.trim());
      message = `Request sent to ${usernameToAdd.trim()}.`;
      usernameToAdd = "";
    } catch (e) {
      error = e instanceof ApiError ? e.message : "Couldn't send that request.";
    }
  }

  async function respond(id, action) {
    await api.respondToRequest(id, action);
    await load();
  }

  async function unfriend(username) {
    await api.removeFriend(username);
    await load();
  }
</script>

<div class="friends-page">
  <h1>Friends</h1>

  <form class="add-form" on:submit|preventDefault={addFriend}>
    <input placeholder="Add by username" bind:value={usernameToAdd} />
    <button class="btn-primary" type="submit">Add</button>
  </form>
  {#if message}<p class="msg">{message}</p>{/if}
  {#if error}<p class="error-text">{error}</p>{/if}

  {#if incoming.length > 0}
    <section>
      <h2>Requests</h2>
      {#each incoming as r (r.id)}
        <div class="row">
          <span>{r.requester.display_name} <span class="muted">@{r.requester.username}</span></span>
          <div class="row-actions">
            <button class="btn-ghost" on:click={() => respond(r.id, "accept")}>Accept</button>
            <button class="btn-ghost" on:click={() => respond(r.id, "decline")}>Decline</button>
          </div>
        </div>
      {/each}
    </section>
  {/if}

  <section>
    <h2>Your friends</h2>
    {#if friends.length === 0}
      <p class="muted">No friends yet — add someone above.</p>
    {/if}
    {#each friends as f (f.id)}
      <div class="row">
        <span>{f.display_name} <span class="muted">@{f.username}</span></span>
        <button class="btn-ghost" on:click={() => unfriend(f.username)}>Remove</button>
      </div>
    {/each}
  </section>
</div>

<style>
  .friends-page {
    flex: 1;
    max-width: 480px;
    margin: 0 auto;
    width: 100%;
    padding: 24px 20px;
  }
  .add-form {
    display: flex;
    gap: 8px;
    margin: 16px 0 4px;
  }
  .add-form input {
    flex: 1;
    padding: 12px 14px;
    border-radius: var(--radius-md);
    border: 1.5px solid var(--muted);
  }
  .msg {
    color: var(--sage);
    font-size: 13px;
  }
  section {
    margin-top: 28px;
  }
  section h2 {
    font-size: 16px;
    margin-bottom: 10px;
  }
  .row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: #fff;
    border: 1px solid var(--muted);
    border-radius: var(--radius-md);
    padding: 12px 14px;
    margin-bottom: 8px;
    font-size: 14px;
  }
  .row-actions {
    display: flex;
    gap: 6px;
  }
  .muted {
    opacity: 0.55;
    font-size: 13px;
  }
</style>
