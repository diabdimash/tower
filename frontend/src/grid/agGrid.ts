// AG Grid (Community) set up once for the app: only the modules the grid
// uses are registered, so the bundle stays small, and its theme reads
// Tower's design tokens, so it follows light and dark with everything else.
import {
  CellStyleModule,
  ClientSideRowModelModule,
  ColumnAutoSizeModule,
  EventApiModule,
  ModuleRegistry,
  RenderApiModule,
  RowApiModule,
  ScrollApiModule,
  TextEditorModule,
  TooltipModule,
  ValidationModule,
  themeQuartz,
} from "ag-grid-community";

ModuleRegistry.registerModules([
  ClientSideRowModelModule,
  CellStyleModule,
  ColumnAutoSizeModule,
  EventApiModule, // listening for scrolls, for the Readings strip
  RenderApiModule,
  RowApiModule, // the rows on screen, for the Readings strip
  ScrollApiModule,
  TextEditorModule, // editing readings (with the core editing it needs)
  TooltipModule,
  ...(import.meta.env.DEV ? [ValidationModule] : []), // explains misconfiguration in development
]);

export const towerGridTheme = themeQuartz.withParams({
  fontFamily: "inherit",
  fontSize: 12,
  headerFontSize: 12,
  headerFontWeight: 500,
  backgroundColor: "var(--surface)",
  foregroundColor: "var(--foreground)",
  headerBackgroundColor: "var(--muted)",
  headerTextColor: "var(--muted-foreground)",
  borderColor: "var(--border)",
  rowBorder: { color: "var(--border)" },
  columnBorder: { color: "var(--border)" },
  accentColor: "var(--primary)",
  rowHoverColor: "var(--accent)",
  spacing: 4,
  rowHeight: 24,
  headerHeight: 28,
  wrapperBorderRadius: 0,
  wrapperBorder: false,
});
