local wezterm = require 'wezterm'
local config = wezterm.config_builder()

-- =====================================================================
-- ⚙️ CORE SETTINGS
-- =====================================================================
-- Work around dropped Shift+letters in Pi on this WezTerm build.
config.enable_kitty_keyboard = false
config.enable_csi_u_key_encoding = false

config.scrollback_lines = 10000 -- was 3500 — pi.dev transcripts get long, keep more history to scroll back through
config.audible_bell = 'Disabled' -- silence the bell instead of a jarring beep while an agent runs
config.window_close_confirmation = 'AlwaysPrompt' -- stops you from nuking a running pi.dev session with a stray Ctrl+W/Alt+F4

-- enable scroll bar
config.enable_scroll_bar = true

-- =====================================================================
-- 🎨 LOOK & FEEL (FONTS, COLOR, THEMES)
-- =====================================================================
local graphite = {
  bg = '#10141C', panel = '#151C26', selection = '#212C3B', border = '#303D4F',
  text = '#DCE4EF', muted = '#8996A8', accent = '#7CA9F5',
  success = '#8BD5A5', warning = '#EBC17A', error = '#F27F89',
}

-- Base Font Configuration (Used by Pi's normal output)
config.font = wezterm.font_with_fallback({
  { family = 'Maple Mono', weight = 'Regular' },
  'Symbols Nerd Font Mono',
})

-- Distinct Font Rules for Bold & Bold-Italic (Used by your User Input & Headers!)
-- This makes Bold and Bold-Italic look like a noticeably different font style in WezTerm.
config.font_rules = {
  {
    intensity = 'Bold',
    italic = false,
    font = wezterm.font_with_fallback({
      { family = 'Maple Mono', weight = 'ExtraBold' },
      'Symbols Nerd Font Mono',
    }),
  },
  {
    intensity = 'Bold',
    italic = true,
    font = wezterm.font_with_fallback({
      {
        family = 'Maple Mono',
        weight = 'Bold',
        style = 'Italic',
        harfbuzz_features = { 'calt=1', 'cv01=1' }, -- Activates Maple Mono's distinct cursive italic glyphs
      },
      'Symbols Nerd Font Mono',
    }),
  },
  {
    intensity = 'Normal',
    italic = true,
    font = wezterm.font_with_fallback({
      { family = 'Maple Mono', weight = 'Regular', style = 'Italic' },
      'Symbols Nerd Font Mono',
    }),
  },
}

config.font_size = 13.0 -- bumped from 12 for readability; live-adjust anytime with Ctrl+= / Ctrl+-
config.line_height = 1.14 -- keep long conversations compact
config.cell_width = 1.0
config.bold_brightens_ansi_colors = 'BrightAndBold'

-- Sharper small text and cleaner box-drawing/block glyphs (used by the pi.dev logo, borders, etc.)
config.freetype_load_target = 'Light'
config.freetype_render_target = 'HorizontalLcd'
config.anti_alias_custom_block_glyphs = true

-- Cursor: steady instead of blinking so it doesn't tug your eye while reading agent output
config.default_cursor_style = 'SteadyBlock'

-- Opaque terminal surfaces.
config.window_background_opacity = 1.0
config.text_background_opacity = 1.0
config.window_decorations = 'INTEGRATED_BUTTONS|RESIZE'
config.integrated_title_button_style = 'Windows'
config.integrated_title_buttons = { 'Hide', 'Maximize', 'Close' }
config.window_padding = {
  left = '2cell',
  right = '2cell',
  top = '1cell',
  bottom = '1cell',
}

if wezterm.target_triple:find 'windows' then
  config.win32_system_backdrop = 'Disable'
end

-- Compact top tabs with native close buttons.
config.hide_tab_bar_if_only_one_tab = false
config.use_fancy_tab_bar = true
config.tab_bar_at_bottom = false
config.show_tab_index_in_tab_bar = false
config.tab_max_width = 24

-- =====================================================================
-- 🚀 STARTUP
-- =====================================================================
wezterm.on('gui-startup', function(cmd)
  local tab, pane, window = wezterm.mux.spawn_window(cmd or {})
  -- window:gui_window():maximize()
end)

-- =====================================================================
-- 🪟 TAB BAR & WINDOW FRAME STYLING
-- =====================================================================
-- Match the titlebar and tab strip to the terminal background.
config.window_frame = {
  font = wezterm.font { family = 'Maple Mono', weight = 'Bold' },
  font_size = 10.0,
  active_titlebar_bg = graphite.bg,
  inactive_titlebar_bg = graphite.bg,
}

config.colors = {
  background = graphite.bg,
  foreground = graphite.text,
  cursor_bg = graphite.accent,
  cursor_fg = graphite.bg,
  cursor_border = graphite.accent,
  selection_bg = graphite.selection,
  selection_fg = graphite.text,
  scrollbar_thumb = graphite.border,
  split = graphite.border,
  ansi = { graphite.bg, graphite.error, graphite.success, graphite.warning,
           graphite.accent, '#BEA9F6', '#8CC9DA', graphite.text },
  brights = { graphite.muted, '#FFA0A6', '#A8ECC0', '#F8D28E',
              '#A6C7FF', '#D5C7FF', '#ADF0F7', '#F5F8FC' },
  tab_bar = {
    background = graphite.bg,
    active_tab = {
      bg_color = graphite.selection, -- Rosé Pine Moon surface
      fg_color = graphite.text,
      intensity = 'Bold',
    },
    inactive_tab = {
      bg_color = graphite.bg,
      fg_color = graphite.muted,
    },
    inactive_tab_hover = {
      bg_color = graphite.selection,
      fg_color = graphite.text,
    },
    new_tab = {
      bg_color = graphite.bg,
      fg_color = graphite.muted,
    },
    new_tab_hover = {
      bg_color = graphite.selection,
      fg_color = graphite.text,
    },
  },
}

-- Icons & accent colors for processes
local PROCESS_ICONS = {
  ['nvim']           = { '', graphite.accent },
  ['vim']            = { '', graphite.accent },
  ['git']            = { '󰊢', graphite.error },
  ['lazygit']        = { '󰊢', graphite.error },
  ['python']         = { '󰌠', '#f6c177' },
  ['python3']        = { '󰌠', '#f6c177' },
  ['node']           = { '󰎙', '#a6da95' },
  ['npm']            = { '󰎙', '#eb6f92' },
  ['pnpm']           = { '󰎙', '#f6c177' },
  ['bun']            = { '󰎙', '#f6c177' },
  ['cargo']          = { '󱘗', graphite.error },
  ['rustc']          = { '󱘗', graphite.error },
  ['go']             = { '󰟓', graphite.accent },
  ['docker']         = { '󰡨', '#3e8fb0' },
  ['docker-compose'] = { '󰡨', '#3e8fb0' },
  ['htop']           = { '󰓅', graphite.accent },
  ['btop']           = { '󰓅', graphite.accent },
  ['top']            = { '󰓅', graphite.accent },
  ['pi']             = { '󰚌', graphite.accent },
  ['zsh']            = { '', graphite.accent },
  ['bash']           = { '', graphite.accent },
  ['fish']           = { '', graphite.accent },
  ['sh']             = { '', graphite.accent },
}

local function clean_process_name(proc)
  if not proc or proc == '' then return '' end
  return proc:gsub('.*[/\\]', ''):gsub('%.exe$', ''):lower()
end

local function clean_tab_info(tab)
  local pane = tab.active_pane
  local explicit_title = tab.tab_title
  if explicit_title and #explicit_title > 0 then
    return '󰉉', graphite.accent, explicit_title
  end

  local proc = clean_process_name(pane.foreground_process_name)
  local title = pane.title or ''

  -- 1. Check if title is user@host: path (standard bash/zsh prompt in Ubuntu/WSL)
  local prompt_path = title:match('^[^@]+@[^:]+:%s*(.-)$')
  if prompt_path then
    prompt_path = prompt_path:gsub('/+$', '')
    if prompt_path == '~' or prompt_path == '' then
      return '', graphite.accent, '~'
    end
    local folder = prompt_path:match('[^/\\]+$') or prompt_path
    return '', graphite.accent, folder
  end

  -- 2. Check for pi agent titles (e.g. 'π - subscription_x' or 'pi - ...')
  local pi_title = title:gsub('–', '-'):gsub('—', '-')
  local pi_match = pi_title:match('^π%s*%-%s*(.*)$') or pi_title:match('^pi%s*%-%s*(.*)$')
  if pi_match then
    return '󰚌', graphite.accent, 'π · ' .. pi_match
  end

  -- 3. Check for raw WSL wrappers (wslhost, wsl, conhost, init)
  if proc == 'wslhost' or proc == 'wsl' or proc == 'conhost' or proc == 'init' then
    local cwd_uri = pane.current_working_dir
    if cwd_uri then
      local path = (type(cwd_uri) == 'userdata' or type(cwd_uri) == 'table') and cwd_uri.file_path or tostring(cwd_uri)
      path = path:gsub('^file://[^/]*', '')
      path = path:gsub('/+$', '')
      local folder = path:match('[^/\\]+$')
      if folder and folder ~= '' then
        return '', graphite.accent, folder
      end
    end
    return '', graphite.error, 'Ubuntu'
  end

  -- 4. Check known process icons
  if PROCESS_ICONS[proc] then
    local icon, color = table.unpack(PROCESS_ICONS[proc])
    return icon, color, proc
  end

  -- 5. Fallback from title or process name
  local display_name = title ~= '' and title or proc
  if display_name == '' then display_name = 'shell' end
  return '', graphite.muted, display_name
end

-- =====================================================================
-- 🏷️ COMPACT TAB FORMATTER (Preserves native close button)
-- =====================================================================
wezterm.on('format-tab-title', function(tab, tabs, panes, config, hover, max_width)
  local icon, icon_color, title = clean_tab_info(tab)
  local index = tostring(tab.tab_index + 1)
  title = wezterm.truncate_right(title, math.max(2, max_width - #index - 5))

  local fg_text = tab.is_active and graphite.text or (hover and graphite.text or graphite.muted)
  local fg_index = tab.is_active and graphite.error or (hover and graphite.accent or graphite.muted)
  local fg_icon = tab.is_active and icon_color or (hover and icon_color or graphite.muted)

  return {
    { Foreground = { Color = fg_index } },
    { Attribute = { Intensity = tab.is_active and 'Bold' or 'Normal' } },
    { Text = ' ' .. index .. ' ' },
    { Foreground = { Color = fg_icon } },
    { Text = icon .. ' ' },
    { Foreground = { Color = fg_text } },
    { Attribute = { Intensity = tab.is_active and 'Bold' or 'Normal' } },
    { Text = title .. ' ' },
  }
end)

-- =====================================================================
-- 📊 STATUS BAR (Compact top right)
-- =====================================================================
wezterm.on('update-status', function(window)
  local clock = wezterm.format {
    { Foreground = { Color = graphite.muted } },
    { Text = ' ' .. wezterm.strftime '%H:%M' .. '  ' },
  }
  -- A changed status rebuilds the fancy tab bar even if the clock still reads
  -- the same minute. The trailing ANSI resets make tab-count changes invisible.
  local tab_count = #window:mux_window():tabs()
  window:set_right_status(clock .. string.rep('\x1b[0m', tab_count))
end)

-- =====================================================================
-- 🐧 CORRECT WSL INTEGRATION
-- =====================================================================
config.default_domain = 'WSL:Ubuntu'
config.default_prog = { 'wsl.exe', '-d', 'Ubuntu', '--cd', '~' } -- Start in Ubuntu home directory

-- =============================================================
-- ⚡ CUSTOM KEYBINDS
-- =============================================================
config.keys = {
  {
    key = 'Enter',
    mods = 'SHIFT',
    action = wezterm.action.SendString '\x1b[13;2u',
  },
  {
    key = 'Enter',
    mods = 'ALT',
    action = wezterm.action.SendString '\x1b[13;3u',
  },
  { key = '"', mods = 'CTRL|SHIFT', action = wezterm.action.SplitVertical { domain = 'CurrentPaneDomain' } },
  { key = '%', mods = 'CTRL|SHIFT', action = wezterm.action.SplitHorizontal { domain = 'CurrentPaneDomain' } },
  { key = 'LeftArrow', mods = 'CTRL|SHIFT', action = wezterm.action.ActivatePaneDirection 'Left' },
  { key = 'RightArrow', mods = 'CTRL|SHIFT', action = wezterm.action.ActivatePaneDirection 'Right' },
  { key = 'UpArrow', mods = 'CTRL|SHIFT', action = wezterm.action.ActivatePaneDirection 'Up' },
  { key = 'DownArrow', mods = 'CTRL|SHIFT', action = wezterm.action.ActivatePaneDirection 'Down' },
  { key = 'Z', mods = 'CTRL|SHIFT', action = wezterm.action.TogglePaneZoomState },
  { key = 'W', mods = 'CTRL|SHIFT|ALT', action = wezterm.action.CloseCurrentPane { confirm = true } },
}

-- =============================================================
-- 🖱️ MOUSE
-- =============================================================
config.mouse_bindings = {
  {
    event = { Down = { streak = 1, button = 'Right' } },
    mods = 'NONE',
    action = wezterm.action.PasteFrom 'Clipboard',
  },
  {
    event = { Drag = { streak = 1, button = 'Left' } },
    mods = 'ALT',
    action = wezterm.action.StartWindowDrag,
  },
}

return config
