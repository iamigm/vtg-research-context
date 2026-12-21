window.VTG_LOCAL_VIDEO=false;
window.VTG_MEDIA={"charades-timelens_01899":"replay/01899.mp4","charades-timelens_02956":"replay/02956.mp4"};

// Reading each small MP4 once lets the browser seek even on static servers without byte ranges.
// file: uses the relative file directly, without a fetch or any network access.
window.vtgClip = async function(path) {
 const url = new URL(path, location.href);
 if (!/^https?:$/.test(url.protocol)) return url.href;
 try {
  const r = await fetch(url, {mode:'same-origin', credentials:'same-origin'});
  if (r.ok) return URL.createObjectURL(await r.blob());
 } catch {}
 return url.href;
};
