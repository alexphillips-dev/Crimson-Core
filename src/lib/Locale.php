<?php
declare(strict_types=1);

namespace CrimsonCore;

// Unraid copies display.locale into the signed-in session in dynamix/template.php.
// Never interpolate the user-provided locale into a path.
function uiLocale(): string
{
    $value = $_SESSION['locale'] ?? $GLOBALS['display']['locale'] ?? '';
    if (!is_string($value)) return 'en';
    return match (strtolower(str_replace('-', '_', $value))) {
        'es', 'es_es', 'es_mx', 'es_419' => 'es',
        'zh', 'zh_cn', 'zh_hans', 'zh_hans_cn', 'zh_sg' => 'zh-CN',
        default => 'en',
    };
}

function messages(string $group): array
{
    static $loaded = [];
    $locale = uiLocale();
    if ($locale === 'en') return [];
    if (!in_array($group, ['panel', 'editor', 'ports', 'panels', 'apps', 'timing'], true)) return [];
    if (isset($loaded[$locale][$group])) return $loaded[$locale][$group];
    $file = dirname(__DIR__) . "/lang/$locale/$group.json";
    $data = is_file($file) && !is_link($file)
        ? json_decode((string)@file_get_contents($file, false, null, 0, 131072), true, 3) : null;
    return $loaded[$locale][$group] = is_array($data)
        ? array_filter($data, static fn($line) => is_string($line) && trim($line) !== '') : [];
}

function tr(string $source, array $values = []): string
{
    $text = messages('panel')[$source] ?? $source;
    if (!$values) return $text;
    $params = [];
    foreach ($values as $name => $value) $params['{' . $name . '}'] = (string)$value;
    return strtr($text, $params);
}

// Deferred scripts execute in document order. Only send the active page's
// dictionary. English labels and formatting are already in the page scripts.
function localeScript(string $group): void
{
    $strings = messages($group);
    if (!$strings) return;
    $data = json_encode((object)$strings, JSON_HEX_TAG | JSON_HEX_APOS | JSON_HEX_AMP | JSON_UNESCAPED_UNICODE | JSON_THROW_ON_ERROR);
    echo "<script defer data-strings='", $data, "' src=\"", asset('locale.js'), "\"></script>\n";
}

const LOCALE_READY = true;
