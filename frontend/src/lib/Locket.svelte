<script>
  export let src;
  export let alt = "";
  export let size = 220;
</script>

<div class="locket" style="--size: {size}px">
  <div class="loop"></div>
  <div class="hinge"></div>
  <div class="bezel">
    <div class="frame">
      <img {src} {alt} loading="lazy" />
    </div>
  </div>
</div>

<style>
  .locket {
    position: relative;
    width: var(--size);
    margin: 0 auto;
    padding-top: calc(var(--size) * 0.16);
  }

  .loop {
    position: absolute;
    top: 0;
    left: 50%;
    transform: translateX(-50%);
    width: calc(var(--size) * 0.16);
    height: calc(var(--size) * 0.16);
    border: calc(var(--size) * 0.032) solid var(--gold);
    border-radius: 50%;
    background: transparent;
  }

  .hinge {
    position: absolute;
    top: calc(var(--size) * 0.13);
    left: 50%;
    transform: translateX(-50%);
    width: calc(var(--size) * 0.34);
    height: calc(var(--size) * 0.05);
    background: var(--gold);
    border-radius: 4px;
  }

  .bezel {
    background: var(--bezel);
    border-radius: calc(var(--size) * 0.5) calc(var(--size) * 0.5) calc(var(--size) * 0.42) calc(var(--size) * 0.42);
    padding: calc(var(--size) * 0.045);
    box-shadow: 0 8px 24px rgba(30, 27, 24, 0.18);
  }

  .frame {
    border-radius: calc(var(--size) * 0.46) calc(var(--size) * 0.46) calc(var(--size) * 0.38) calc(var(--size) * 0.38);
    overflow: hidden;
    border: calc(var(--size) * 0.01) solid var(--gold);
    aspect-ratio: 1 / 1.08;
  }

  .frame img {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
  }
</style>
