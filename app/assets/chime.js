/* Som da Library: sinos feitos com WebAudio, sem arquivo de áudio, e a vibração
   do aparelho. Library.chime('amen' | 'seal' | 'tap'), chamado dentro de um toque
   do comprador (o navegador só deixa tocar assim). Carregado depois do library.js. */
(function () {
  'use strict';

  // sinos em sequência (bells, a cada gap segundos) sobre um acorde suave (pad)
  var SOUNDS = {
    tap: { bells: [880], gap: 0, length: 1.1, volume: 0.11, buzz: 20 },
    amen: { bells: [587.33, 880], gap: 0.24, length: 2.6, volume: 0.14, pad: [293.66, 369.99, 440], padLength: 3, padVolume: 0.03, buzz: [28, 50, 28] },
    seal: { bells: [523.25, 659.25, 783.99, 1046.5], gap: 0.2, length: 2.8, volume: 0.13, pad: [261.63, 329.63, 392], padLength: 3.6, padVolume: 0.035, buzz: [40, 60, 40, 60, 80] }
  };

  var context = null;

  // Liga as notas a um volume que sobe em `attack` segundos e some em `length`.
  function play(freqs, at, length, volume, attack) {
    var out = context.createGain();
    out.gain.setValueAtTime(0.0001, at);
    out.gain.exponentialRampToValueAtTime(volume, at + attack);
    out.gain.exponentialRampToValueAtTime(0.0001, at + length);
    out.connect(context.destination);
    freqs.forEach(function (note) {
      var osc = context.createOscillator();
      var gain = context.createGain();
      osc.type = 'sine';
      osc.frequency.value = note[0];
      gain.gain.value = note[1];
      osc.connect(gain);
      gain.connect(out);
      osc.start(at);
      osc.stop(at + length + 0.05);
    });
  }

  Library.chime = function (kind) {
    var sound = SOUNDS[kind] || SOUNDS.amen;
    // O som é enfeite: se o aparelho não deixar, a página segue sem ele.
    try {
      if (navigator.vibrate) navigator.vibrate(sound.buzz);
      var Audio = window.AudioContext || window.webkitAudioContext;
      if (!Audio) return;
      context = context || new Audio();
      if (context.state === 'suspended') context.resume();
      var at = context.currentTime + 0.03;
      sound.bells.forEach(function (freq, i) {
        // um sino: a nota e três parciais
        play([[freq, 1], [freq * 2, 0.32], [freq * 2.76, 0.16], [freq * 5.4, 0.05]], at + sound.gap * i, sound.length, sound.volume, 0.015);
      });
      if (sound.pad) play(sound.pad.map(function (freq) { return [freq, 1]; }), at, sound.padLength, sound.padVolume, 0.5);
    } catch (e) {}
  };
})();
