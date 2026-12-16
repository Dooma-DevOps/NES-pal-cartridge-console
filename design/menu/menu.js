(() => {
  const main = document.querySelector("main");
  const status = document.querySelector("#status");
  const tabs = [...document.querySelectorAll("[data-view]")];
  const dialog = document.querySelector("dialog");
  const gamepadKeys = new Map([[0, "Enter"], [1, "Escape"], [12, "ArrowUp"], [13, "ArrowDown"], [14, "ArrowLeft"], [15, "ArrowRight"]]);
  const sample = [
    { title: "Signal Ridge", timing: "pal", mapper: 0, starter_mapper_candidate: true },
    { title: "Moon Garden", timing: "pal", mapper: 1, starter_mapper_candidate: false },
    { title: "Night Relay", timing: "multi", mapper: 0, starter_mapper_candidate: true },
  ];
  const screens = ["play", "controllers", "storage", "system"];
  const pageSize = 6;
  let view = "play";
  let games = sample;
  let selected = 0;
  let sampleLibrary = true;
  let controller = false;
  let usb = false;
  let powered = true;
  let message = "";

  function el(tag, label, className) {
    const node = document.createElement(tag);
    if (label) node.textContent = label;
    if (className) node.className = className;
    return node;
  }

  function row(label, action, options = {}) {
    const button = el("button", label, "item" + (options.selected ? " selected" : ""));
    button.type = "button";
    if (options.cartridge) button.classList.add("cartridge");
    if (options.status) button.append(el("span", options.status, "small"));
    if (options.disabled) button.setAttribute("aria-disabled", "true");
    button.addEventListener("click", () => {
      if (!options.disabled) action();
    });
    return button;
  }

  function fact(parent, label, value) {
    const factBox = el("div", "", "fact");
    factBox.append(el("span", label), el("strong", value));
    parent.append(factBox);
  }

  function panel(label, headline, detail) {
    const node = el("section", "", "panel");
    node.append(el("div", label, "sub"), el("h2", headline));
    if (detail) node.append(el("p", detail));
    return node;
  }

  function confirmAction(title, description, verb, action) {
    dialog.returnValue = "cancel";
    document.querySelector("#dialog-title").textContent = title;
    document.querySelector("#dialog-body").textContent = description;
    document.querySelector("#accept").textContent = verb;
    dialog.addEventListener("close", function onClose() {
      if (dialog.returnValue === "accept") action();
    }, { once: true });
    dialog.showModal();
  }

  function setView(name) {
    view = name;
    message = "";
    render();
  }

  function inputIndex(left) {
    const input = el("input");
    input.id = "import-index";
    input.type = "file";
    input.accept = ".json,application/json";
    input.hidden = true;
    input.addEventListener("change", async () => {
      try {
        const file = input.files[0];
        if (!file || file.size > 2 * 1024 * 1024) throw Error("Select a library.json file under 2 MiB.");
        const data = JSON.parse(await file.text());
        if (data.schema !== 1 || !Array.isArray(data.games) ||
            !data.games.every(game => game && typeof game.title === "string" && Number.isInteger(game.mapper))) {
          throw Error("Choose the library.json created by pal_media.py.");
        }
        games = data.games.slice(0, 300);
        selected = 0;
        sampleLibrary = false;
        message = "Library index loaded.";
        view = "play";
      } catch (error) {
        message = error.message;
      }
      render();
    });
    const pick = el("label", "Open a library index", "primary");
    pick.htmlFor = input.id;
    pick.tabIndex = 0;
    pick.addEventListener("keydown", event => {
      if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        input.click();
      }
    });
    left.append(pick, input);
  }

  function render() {
    tabs.forEach(tab => {
      if (tab.dataset.view === view) tab.setAttribute("aria-current", "page");
      else tab.removeAttribute("aria-current");
    });
    status.textContent = controller ? "Player 1 connected" : "Controller disconnected";
    const left = el("section", "", "stack");
    let right;
    if (!powered) {
      left.append(el("h1", "Console off"), row("Power on", () => {powered = true; setView("play");}));
      right = panel("Power", "Ready for standby", "On the console, the Power button starts the game hardware.");
    } else if (view === "play") {
      left.append(el("h1", "Game library"),
        row("Play cartridge", () => confirmAction("Play cartridge", "Select the physical slot and reset the game core.", "Play",
          () => {message = "Cartridge launch requested in preview."; render();}),
        {cartridge: true, disabled: usb}),
        el("p", sampleLibrary ? "Sample library" : "microSD games", "sub"));
      const first = Math.floor(selected / pageSize) * pageSize;
      games.slice(first, first + pageSize).forEach((game, position) => left.append(row(game.title, () => {
        const i = first + position;
        if (i !== selected) {selected = i; render(); focusItem(position + 1); return;}
        message = game.starter_mapper_candidate
          ? "Game launch requested in preview." : "This title needs an additional mapper.";
        render();
        focusItem(position + 1);
      }, {selected:first+position===selected, disabled:usb})));
      if (first > 0) left.append(row("Previous games", () => {selected = first - pageSize; render(); focusItem(1);}, {disabled:usb}));
      if (first + pageSize < games.length) {
        left.append(row("More games", () => {selected = first + pageSize; render(); focusItem(1);}, {disabled:usb}));
      }
      if (!usb) inputIndex(left);
      const game = games[selected];
      if (sampleLibrary && selected === 0) {
        right = el("section", "", "panel cover");
        const picture = el("img");
        picture.src = "Signal-Ridge.png";
        picture.alt = "Pixel landscape with a radio tower";
        const caption = el("div", "", "label");
        caption.append(el("h2", game.title), el("p", "PAL · Mapper 0"));
        right.append(picture, caption);
      } else if (game) {
        right = panel("Cartridge image", game.title);
        fact(right, "Timing", String(game.timing || "unknown").toUpperCase());
        fact(right, "Mapper", String(game.mapper));
        fact(right, "Starter mapper", game.starter_mapper_candidate ? "Candidate" : "Needs additional support");
      } else {
        right = panel("microSD", "Library is empty", "Add .nes files and rebuild the library index.");
      }
    } else if (view === "controllers") {
      left.append(el("h1", "Controllers"),
        row(controller ? "Disconnect Player 1" : "Simulate the Pair button", () => {controller=!controller; render();}));
      right = controller
        ? panel("Bluetooth", "Player 1 connected", "Use the D-pad to move and A to select.")
        : panel("Bluetooth", "Pair a controller", "Press Pair on the console, then put your controller in pairing mode.");
      fact(right, "Player 2", "Available");
    } else if (view === "storage") {
      left.append(el("h1", "Storage"), row(usb ? "Simulate USB eject" : "Enter USB file transfer", () => {
        usb = !usb; render();
      }));
      right = usb
        ? panel("USB-C", "File transfer active", "Copy games and saves on your computer. Eject NES-SD before returning to the game library.")
        : panel("microSD", "Console library available", "File transfer pauses the library while your computer has the card.");
      fact(right, "Card owner", usb ? "Computer" : "Console");
      fact(right, "Drive name", "NES-SD");
    } else {
      left.append(el("h1", "System"),
        row("Firmware update", () => {message = "Copy the update file to the card, eject the drive, then verify the file on the console."; render();}, {disabled:usb}),
        row("Shut down", () => confirmAction("Shut down", "Finish writing saves and turn off the game board.", "Shut down",
          () => {powered=false; render();}), {disabled:usb}));
      right = panel("Display and audio", "PAL output", "The HDMI scaler sends original mono audio to both channels.");
      fact(right, "Refresh target", "50 Hz");
      fact(right, "Mode", "4:3");
      fact(right, "Firmware", "Reference preview");
    }
    if (message) {
      const notice = el("p", message, "notice");
      notice.setAttribute("role", "status");
      right.append(notice);
    }
    main.replaceChildren(left, right);
  }

  function actions() {
    return [...main.querySelectorAll("button:not([aria-disabled=true]), label[tabindex]")];
  }

  function focusItem(i) {
    const all = actions();
    all[Math.min(i, all.length - 1)]?.focus();
  }

  function navigate(key) {
    if (dialog.open) {
      if (key === "Escape") dialog.close("cancel");
      if (key === "Enter") document.activeElement?.click();
      return key === "Escape" || key === "Enter";
    }
    if (key === "ArrowLeft" || key === "ArrowRight") {
      const i = screens.indexOf(view);
      setView(screens[(i + (key === "ArrowLeft" ? -1 : 1) + screens.length) % screens.length]);
      focusItem(0);
    } else if (key === "ArrowUp" || key === "ArrowDown") {
      const all = actions();
      if (!all.length) return true;
      const i = all.indexOf(document.activeElement);
      all[i < 0 ? 0 : (i + (key === "ArrowUp" ? -1 : 1) + all.length) % all.length].focus();
    } else if (key === "Escape") {
      setView("play");
      focusItem(0);
    } else {
      return false;
    }
    return true;
  }

  tabs.forEach(tab => tab.addEventListener("click", () => setView(tab.dataset.view)));
  window.addEventListener("keydown", event => {
    if (dialog.open && event.key === "Enter") return;
    if (navigate(event.key)) event.preventDefault();
  });
  let held = new Set();
  function pollGamepad() {
    const pad = [...(navigator.getGamepads?.() || [])].find(Boolean);
    const current = new Set();
    for (const [index, key] of gamepadKeys) {
      if (pad?.buttons[index]?.pressed) {
        current.add(index);
        if (!held.has(index)) {
          if (key === "Enter" && !dialog.open) {
            if (document.activeElement === document.body) focusItem(0);
            else if (document.activeElement.tagName === "LABEL") {
              document.getElementById(document.activeElement.htmlFor)?.click();
            } else document.activeElement.click();
          } else navigate(key);
        }
      }
    }
    held = current;
    requestAnimationFrame(pollGamepad);
  }
  render();
  requestAnimationFrame(pollGamepad);
})();
