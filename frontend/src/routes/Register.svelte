<script>
  import { api, ApiError } from "../lib/api.js";
  import { token, currentUser, navigate } from "../lib/stores.js";

  let username = "";
  let email = "";
  let displayName = "";
  let password = "";
  let error = "";
  let loading = false;

  async function submit() {
    error = "";
    loading = true;
    try {
      const res = await api.register({
        username,
        email,
        display_name: displayName,
        password,
      });
      token.set(res.access_token);
      currentUser.set(await api.me());
      navigate("/feed");
    } catch (e) {
      error = e instanceof ApiError ? e.message : "Something went wrong. Try again.";
    } finally {
      loading = false;
    }
  }
</script>

<div class="auth-page">
  <h1 class="wordmark">locket</h1>
  <p class="tagline">make an account for your close few</p>

  <form on:submit|preventDefault={submit}>
    <div class="field">
      <label for="dn">Display name</label>
      <input id="dn" bind:value={displayName} required maxlength="64" />
    </div>
    <div class="field">
      <label for="un">Username</label>
      <input id="un" bind:value={username} required pattern="[a-zA-Z0-9_.]+" maxlength="32" />
    </div>
    <div class="field">
      <label for="em">Email</label>
      <input id="em" type="email" bind:value={email} required />
    </div>
    <div class="field">
      <label for="pw">Password</label>
      <input id="pw" type="password" bind:value={password} required minlength="8" autocomplete="new-password" />
    </div>
    {#if error}<p class="error-text">{error}</p>{/if}
    <button class="btn-primary" type="submit" disabled={loading}>
      {loading ? "Creating account…" : "Create account"}
    </button>
  </form>

  <p class="switch">
    Already have one? <a href="#/login">Sign in</a>
  </p>
</div>

<style>
  .auth-page {
    max-width: 360px;
    margin: 6vh auto 0;
    padding: 0 24px 40px;
    text-align: center;
  }
  .wordmark {
    font-size: 40px;
    font-weight: 700;
  }
  .tagline {
    font-family: var(--font-hand);
    font-size: 20px;
    color: var(--sage);
    margin: 4px 0 32px;
  }
  form {
    text-align: left;
  }
  .btn-primary {
    width: 100%;
  }
  .switch {
    margin-top: 20px;
    font-size: 14px;
    opacity: 0.8;
  }
  .switch a {
    color: var(--coral);
    font-weight: 600;
    text-decoration: none;
  }
</style>
