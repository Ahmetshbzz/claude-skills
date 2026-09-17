# HeroUI Web Component Patterns

## Compound API

Prefer package-provided compound parts:

```tsx
<Card>
  <Card.Header>
    <Card.Title>Title</Card.Title>
    <Card.Description>Description</Card.Description>
  </Card.Header>
  <Card.Content>Content</Card.Content>
</Card>
```

Before using a less common component, inspect installed type files:

```bash
sed -n '1,180p' node_modules/@heroui/react/dist/components/modal/modal.d.ts
```

## v3.2 Toggle Composition

Use the explicit content/control structure:

```tsx
<Checkbox defaultSelected>
  <Checkbox.Content>
    <Checkbox.Control>
      <Checkbox.Indicator />
    </Checkbox.Control>
    Label text
  </Checkbox.Content>
</Checkbox>
```

```tsx
<RadioGroup defaultValue="balanced" aria-label="Pace">
  <Radio value="fast">
    <Radio.Content>
      <Radio.Control>
        <Radio.Indicator />
      </Radio.Control>
      Fast
    </Radio.Content>
  </Radio>
</RadioGroup>
```

```tsx
<Switch defaultSelected>
  <Switch.Content>
    <Switch.Control>
      <Switch.Thumb />
    </Switch.Control>
    Live mode
  </Switch.Content>
</Switch>
```

Do not put `Label` inside `*.Content` for these controls in v3.2.

## Overlays

Use trigger/content composition and avoid nested buttons:

```tsx
<Dropdown>
  <Dropdown.Trigger>Menu</Dropdown.Trigger>
  <Dropdown.Popover>
    <Dropdown.Menu aria-label="Actions">
      <Dropdown.Item id="edit">Edit</Dropdown.Item>
    </Dropdown.Menu>
  </Dropdown.Popover>
</Dropdown>
```

If wrapping a HeroUI `Button` inside a trigger produces `<button><button>`, use the trigger’s own styling or a non-interactive child instead.

## Collections

For list/menu/table items with icons or complex children, provide accessible text:

```tsx
<ListBoxItem id="brief" textValue="Brief">
  <ListBoxItem.Indicator />
  Brief
</ListBoxItem>
```

## Forms

- Keep inputs controlled or uncontrolled, not both.
- Use `aria-label` when a visible label is absent.
- Use `FieldError`, `Description`, and `Label` when the component family supports them.
- Validate external data with Zod/Valibot/ArkType before rendering remote values.

## Tables

- Use `Table.ScrollContainer` for responsive tables.
- Keep row keys stable.
- For expandable/tree rows or virtualized lists, verify against installed types and official examples; these APIs have changed across v3 releases.
