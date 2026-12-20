# Move inventory and equipment under Assets

## Objective

Place the solo inventory and equipment notice in the Assets menu instead of below the character statistics.

## Initial state

The `#inventory` details element rendered directly inside the world panel, below the character stats. The Assets button opened a separate panel containing the monster portrait and client artwork dropdowns.

## Actions

- Moved the existing Inventory and equipment details element into `#assets-panel`.
- Preserved the five unavailable backpack-position entries and the unavailable equipment/item-action notice.
- Removed the standalone world-panel inventory element.
- Updated Playwright coverage to require the inventory dropdown in Assets and confirm it is absent from the world panel.

## Verification

Ran the focused browser tests:

```sh
.venv/bin/python -m unittest web.tests.test_movement_playwright.SoloMovementTests.test_inventory_view_reports_unavailable_item_data
.venv/bin/python -m unittest web.tests.test_movement_playwright.SoloMovementTests.test_assets_popup_contains_artwork_galleries
```

## Final state

Inventory and equipment are part of the Assets panel and retain their existing fallback content.
