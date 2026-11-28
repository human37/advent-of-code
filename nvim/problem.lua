-- Highlights the emphasised text in the code blocks of an AoC problem.md.
-- `aoc pull` keeps the Markdown free of markup and saves the spans next to it in
-- .problem.emphasis.json as [line, start_byte, end_byte] (all 0-based).
-- `aoc` symlinks this file into Neovim's site/plugin directory, so it applies
-- however the file is opened.

local ns = vim.api.nvim_create_namespace("aoc_problem")
local group = vim.api.nvim_create_augroup("aoc_problem", { clear = true })

local function set_highlight()
  local warn = vim.api.nvim_get_hl(0, { name = "DiagnosticWarn", link = false })
  vim.api.nvim_set_hl(0, "AocEmphasis", { bold = true, fg = warn.fg or "#ffd75f" })
end

local function render(buf)
  local name = vim.api.nvim_buf_get_name(buf)
  if vim.fs.basename(name) ~= "problem.md" then
    return
  end
  vim.api.nvim_buf_clear_namespace(buf, ns, 0, -1)
  local file = io.open(vim.fs.dirname(name) .. "/.problem.emphasis.json")
  if not file then
    return
  end
  local ok, spans = pcall(vim.json.decode, file:read("*a"))
  file:close()
  if not ok or type(spans) ~= "table" then
    return
  end
  for _, span in ipairs(spans) do
    -- pcall: a span no longer fits if the file was edited after the pull.
    pcall(vim.api.nvim_buf_set_extmark, buf, ns, span[1], span[2], {
      end_col = span[3],
      hl_group = "AocEmphasis",
      priority = 200,
    })
  end
end

set_highlight()
vim.api.nvim_create_autocmd("ColorScheme", { group = group, callback = set_highlight })
vim.api.nvim_create_autocmd("BufReadPost", {
  group = group,
  pattern = "problem.md",
  callback = function(event)
    render(event.buf)
  end,
})

for _, buf in ipairs(vim.api.nvim_list_bufs()) do
  if vim.api.nvim_buf_is_loaded(buf) then
    render(buf)
  end
end
