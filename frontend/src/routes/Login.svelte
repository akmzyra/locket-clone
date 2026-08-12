<script>
  import { api, ApiError } from "../lib/api.js";
  import { token, currentUser, navigate } from "../lib/stores.js";

  let usernameOrEmail = "";
  let password = "";
  let error = "";
  let loading = false;

  async function submit() {
    error = "";
    loading = true;
    try {
      const res = await api.login({ username_or_email: usernameOrEmail, password });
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
  <p class="tagline">a little photo, sent to a few people</p>

  <form on:submit|preventDefault={submit}>
    <div class="field">
      <label for="uoe">Username or email</label>
      <input id="uoe" bind:value={usernameOrEmail} required autocomplete="username" />
    </div>
    <div class="field">
      <label for="pw">Password</label>
      <input id="pw" type="password" bind:value={password} required autocomplete="current-password" />
    </div>
    {#if error}<p class="error-text">{error}</p>{/if}
    <button class="btn-primary" type="submit" disabled={loading}>
      {loading ? "Signing in…" : "Sign in"}
    </button>
  </form>

  <p class="switch">
    New here? <a href="#/register">Create an account</a>
  </p>
</div>

<style>
  .auth-page {
    max-width: 360px;
    margin: 12vh auto 0;
    padding: 0 24px;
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
