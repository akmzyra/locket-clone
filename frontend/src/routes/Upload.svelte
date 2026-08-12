<script>
  import { api, ApiError } from "../lib/api.js";
  import { navigate } from "../lib/stores.js";

  let fileInput;
  let previewUrl = null;
  let file = null;
  let caption = "";
  let error = "";
  let loading = false;

  function onFileChange(e) {
    file = e.target.files[0];
    previewUrl = file ? URL.createObjectURL(file) : null;
  }

  async function submit() {
    if (!file) {
      error = "Choose a photo first.";
      return;
    }
    error = "";
    loading = true;
    try {
      const formData = new FormData();
      formData.append("file", file);
      if (caption.trim()) formData.append("caption", caption.trim());
      await api.uploadPhoto(formData);
      navigate("/feed");
    } catch (e) {
      error = e instanceof ApiError ? e.message : "Couldn't send that photo. Try again.";
    } finally {
      loading = false;
    }
  }
</script>

<div class="upload-page">
  <h1>Send a photo</h1>
  <p class="sub">Friends who accepted you will see it in their feed.</p>

  <button class="picker" on:click={() => fileInput.click()}>
    {#if previewUrl}
      <img src={previewUrl} alt="preview" />
    {:else}
      <span class="plus">+</span>
      <span>Choose a photo</span>
    {/if}
  </button>
  <input
    bind:this={fileInput}
    type="file"
    accept="image/png, image/jpeg, image/webp"
    on:change={onFileChange}
    hidden
  />

  <div class="field caption-field">
    <label for="cap">Caption (optional)</label>
    <input id="cap" bind:value={caption} maxlength="280" placeholder="what's happening…" />
  </div>

  {#if error}<p class="error-text">{error}</p>{/if}

  <button class="btn-primary" on:click={submit} disabled={loading}>
    {loading ? "Sending…" : "Send to friends"}
  </button>
</div>

<style>
  .upload-page {
    flex: 1;
    max-width: 420px;
    margin: 0 auto;
    width: 100%;
    padding: 24px 20px;
    text-align: center;
  }
  .sub {
    margin: 6px 0 24px;
    opacity: 0.7;
    font-size: 14px;
  }
  .picker {
    width: 100%;
    aspect-ratio: 1;
    max-width: 320px;
    background: #fff;
    border: 2px dashed var(--muted);
    border-radius: var(--radius-lg);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 8px;
    color: var(--ink);
    opacity: 0.75;
    font-weight: 500;
    overflow: hidden;
    margin: 0 auto;
  }
  .picker img {
    width: 100%;
    height: 100%;
    object-fit: cover;
  }
  .plus {
    font-size: 40px;
    font-family: var(--font-display);
    color: var(--coral);
  }
  .caption-field {
    margin-top: 20px;
    text-align: left;
  }
  .btn-primary {
    width: 100%;
    margin-top: 8px;
  }
</style>
