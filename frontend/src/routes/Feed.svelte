<script>
  import { onMount } from "svelte";
  import { api } from "../lib/api.js";
  import { currentUser } from "../lib/stores.js";
  import Locket from "../lib/Locket.svelte";

  let photos = [];
  let loading = true;
  let openComments = null;
  let commentDraft = "";

  const EMOJIS = ["❤️", "😂", "😮", "🔥", "🥹"];

  async function load() {
    loading = true;
    photos = await api.feed();
    loading = false;
  }

  onMount(load);

  function myReaction(photo) {
    return photo.reactions.find((r) => r.author.id === $currentUser?.id);
  }

  async function toggleReaction(photo, emoji) {
    const mine = myReaction(photo);
    if (mine && mine.emoji === emoji) {
      await api.unreact(photo.id);
    } else {
      await api.react(photo.id, emoji);
    }
    await load();
  }

  async function submitComment(photo) {
    if (!commentDraft.trim()) return;
    await api.comment(photo.id, commentDraft.trim());
    commentDraft = "";
    await load();
  }

  function timeAgo(dateStr) {
    const diff = (Date.now() - new Date(dateStr + "Z")) / 1000;
    if (diff < 60) return "just now";
    if (diff < 3600) return `${Math.floor(diff / 60)}m ago`;
    if (diff < 86400) return `${Math.floor(diff / 3600)}h ago`;
    return `${Math.floor(diff / 86400)}d ago`;
  }
</script>

<div class="feed-page">
  <header>
    <h1>glimpse</h1>
  </header>

  {#if loading}
    <p class="empty">etching your glimpse...</p>
  {:else if photos.length === 0}
    <div class="empty-state">
      <p class="hand">nothing here yet</p>
      <p>Add a friend and send your first photo to see it appear here.</p>
    </div>
  {:else}
    <div class="stack">
      {#each photos as photo (photo.id)}
        <article class="card">
          <Locket src={photo.image_url} alt={photo.caption || "shared photo"} size={230} />
          <p class="meta">
            <strong>{photo.owner.display_name}</strong>
            <span class="dot">·</span>
            <span>{timeAgo(photo.created_at)}</span>
          </p>
          {#if photo.caption}
            <p class="caption">{photo.caption}</p>
          {/if}

          <div class="reactions">
            {#each EMOJIS as emoji}
              <button
                class="emoji"
                class:selected={myReaction(photo)?.emoji === emoji}
                on:click={() => toggleReaction(photo, emoji)}
                aria-label={`react ${emoji}`}
              >
                {emoji}
              </button>
            {/each}
          </div>

          <button
            class="comments-toggle"
            on:click={() => (openComments = openComments === photo.id ? null : photo.id)}
          >
            {photo.comments.length > 0 ? `${photo.comments.length} comment${photo.comments.length === 1 ? "" : "s"}` : "Add a comment"}
          </button>

          {#if openComments === photo.id}
            <div class="comments">
              {#each photo.comments as c (c.id)}
                <p class="comment"><strong>{c.author.display_name}</strong> {c.body}</p>
              {/each}
              <form on:submit|preventDefault={() => submitComment(photo)}>
                <input placeholder="Say something nice…" bind:value={commentDraft} maxlength="500" />
                <button class="btn-ghost" type="submit">Post</button>
              </form>
            </div>
          {/if}
        </article>
      {/each}
    </div>
  {/if}
</div>

<style>
  .feed-page {
    flex: 1;
    max-width: 480px;
    margin: 0 auto;
    width: 100%;
    padding: 24px 20px 12px;
  }
  header {
    text-align: center;
    margin-bottom: 20px;
  }
  header h1 {
    font-size: 28px;
  }
  .empty,
  .empty-state {
    text-align: center;
    margin-top: 15vh;
    color: var(--ink);
    opacity: 0.7;
  }
  .hand {
    font-family: var(--font-hand);
    font-size: 26px;
    color: var(--sage);
    opacity: 1;
    margin-bottom: 6px;
  }
  .stack {
    display: flex;
    flex-direction: column;
    gap: 44px;
  }
  .card {
    text-align: center;
  }
  .meta {
    margin: 14px 0 0;
    font-size: 14px;
  }
  .dot {
    opacity: 0.4;
    margin: 0 4px;
  }
  .caption {
    font-family: var(--font-hand);
    font-size: 20px;
    color: var(--ink);
    margin: 6px 0 0;
  }
  .reactions {
    display: flex;
    justify-content: center;
    gap: 8px;
    margin-top: 14px;
  }
  .emoji {
    background: #fff;
    border: 1.5px solid var(--muted);
    border-radius: 999px;
    font-size: 18px;
    padding: 6px 10px;
  }
  .emoji.selected {
    border-color: var(--coral);
    background: var(--coral-dim);
  }
  .comments-toggle {
    background: transparent;
    color: var(--sage);
    font-size: 13px;
    font-weight: 600;
    margin-top: 10px;
  }
  .comments {
    margin-top: 10px;
    text-align: left;
    background: #fff;
    border-radius: var(--radius-md);
    border: 1px solid var(--muted);
    padding: 12px 14px;
  }
  .comment {
    font-size: 14px;
    margin: 0 0 8px;
  }
  .comments form {
    display: flex;
    gap: 8px;
    margin-top: 8px;
  }
  .comments input {
    flex: 1;
    padding: 8px 12px;
    border-radius: 999px;
    border: 1.5px solid var(--muted);
  }
</style>
