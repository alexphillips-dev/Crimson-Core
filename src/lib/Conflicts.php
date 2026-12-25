<?php
declare(strict_types=1);

namespace CrimsonCore;

// Plugin Manager registers the installer filename, which can differ from the
// runtime folder. Match whole identifiers, independent of case and separators.
const THEME_PLUGINS = [
    'aetherglass' => 'Aether Glass',
    'archivek17' => 'Archive K-17',
    'auroratheme' => 'Aurora Theme',
    'auroraunraid' => 'AuroraUnraid',
    'bongittheme' => 'Ginkgo',
    'cyberpunktheme' => 'Cyberpunk Theme',
    'darktheme' => 'Dark Theme',
    'draculatheme' => 'Dracula',
    'glasstheme' => 'Glass Theme',
    'hexgridtheme' => 'Hexgrid',
    'modernthemeengine' => 'Modern UI & Theme Engine',
    'neoraid' => 'Neoraid',
    'paritytheme' => 'Parity Theme',
    'phosphortheme' => 'Phosphor',
    'starfieldtheme' => 'Starfield',
    'themeeffects' => 'Theme Effects',
    'themeengine' => 'Theme Engine',
    'themestudio' => 'Theme Studio',
    'themeui' => 'ThemeUI',
    'tidemarktheme' => 'Tidemark',
    'unraidcustomui' => 'Custom UI',
    'unraidresponsivetheme' => 'Unraid Responsive Theme',
    'unraidthemepark' => 'Unraid Theme Park',
    'unraidthemer' => 'Unraid Themer',
    'xtheme' => 'XTheme',
];

// A new plugin can identify itself in its Plugin Manager description. Require
// an explicit global theme description, never a bare mention of theme support.
function describesWebGuiTheme(string $directory): bool
{
    $readme = $directory . '/README.md';
    if (is_link($directory) || is_link($readme) || !is_file($readme)) {
        return false;
    }
    $text = @file_get_contents($readme, false, null, 0, 512);
    if (!$text) {
        return false;
    }
    $text = trim(str_replace(['#', '*', '_'], '', strip_tags($text)));
    return (bool)preg_match('~(?:^|\n|[.:] +|\bis +)\h*(?:an? +(?:[\w-]+,? +){0,4})?'
        . '(?:(?:unraid(?: +web\h*(?:gui|ui))?|web\h*(?:gui|ui)) +theme|'
        . 'theme(?: +plugin)? +for +(?:the +)?unraid)\b'
        . '(?! +(support|compatibility|integration|detector|switcher)\b)~i', $text);
}

function scanThemePlugins(string $registry, string $plugins): array
{
    $found = [];
    foreach (glob($registry . '/*.plg', GLOB_NOSORT) ?: [] as $link) {
        // Only live registrations count. Uninstall leaves settings on flash.
        if (!is_link($link)) {
            continue;
        }
        $name = basename($link, '.plg');
        if (!preg_match('/^[a-z0-9][a-z0-9._-]*$/iD', $name)) {
            continue;
        }
        $base = preg_replace('/[._-](?:dev|beta|stable|main|v?\d+(?:\.\d+)*(?:-beta\d*)?)$/iD', '', $name);
        $id = strtolower(str_replace(['.', '_', '-'], '', $base));
        if ($id === 'crimsoncore') {
            continue;
        }
        $title = THEME_PLUGINS[$id] ?? null;
        if (($title !== null || describesWebGuiTheme("$plugins/$name")) && is_file($link)) {
            $found[] = $title ?? $name;
        }
    }
    sort($found, SORT_NATURAL | SORT_FLAG_CASE);
    return array_values(array_unique($found));
}

function themeConflicts(): array
{
    // Share a single snapshot between the head and panel for this request.
    // CLI renders the offline preview, which must be independent of its host.
    static $themes;
    return $themes ??= PHP_SAPI === 'cli' ? [] : scanThemePlugins('/var/log/plugins', dirname(__DIR__, 2));
}
