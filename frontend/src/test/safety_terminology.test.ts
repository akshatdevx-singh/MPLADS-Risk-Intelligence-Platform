import { describe, it, expect } from 'vitest';
import * as fs from 'fs';
import * as path from 'path';

describe('Frontend Safety Terminology Audit', () => {
  const PROHIBITED_WORDS = [
    'fraud',
    'fraudulent',
    'corrupt',
    'corruption',
    'criminal',
    'embezzlement',
    'scam',
    'guilty',
    'criminal intent',
  ];

  function getAllSourceFiles(dir: string, fileList: string[] = []): string[] {
    const files = fs.readdirSync(dir);
    for (const file of files) {
      const filePath = path.join(dir, file);
      const stat = fs.statSync(filePath);
      if (stat.isDirectory()) {
        if (file !== 'test' && file !== 'node_modules') {
          getAllSourceFiles(filePath, fileList);
        }
      } else if (file.endsWith('.ts') || file.endsWith('.tsx')) {
        if (!file.includes('.test.')) {
          fileList.push(filePath);
        }
      }
    }
    return fileList;
  }

  it('verifies that frontend source files contain zero prohibited accusatory terms', () => {
    const srcDir = path.resolve(__dirname, '..');
    const sourceFiles = getAllSourceFiles(srcDir);

    expect(sourceFiles.length).toBeGreaterThan(10);

    const violations: { file: string; line: number; word: string; text: string }[] = [];

    for (const filePath of sourceFiles) {
      const content = fs.readFileSync(filePath, 'utf-8');
      const lines = content.split('\n');

      lines.forEach((line, index) => {
        const lower = line.toLowerCase();
        for (const word of PROHIBITED_WORDS) {
          // Check for word boundary
          const regex = new RegExp(`\\b${word}\\b`, 'i');
          if (regex.test(lower)) {
            // Check if it's a disclaimer explicitly explaining that this is NOT fraud / criminal
            const isExplanatoryNegation =
              lower.includes('not a determination of fraud') ||
              lower.includes('not constitute findings of fraud') ||
              lower.includes('does not imply guilt, fraud') ||
              lower.includes('this does not mean fraud') ||
              lower.includes('not establish fraud') ||
              lower.includes('does it detect fraud') ||
              lower.includes('does not detect fraud') ||
              lower.includes('does not determine fraud') ||
              lower.includes('not determine fraud') ||
              lower.includes('no accusatory terminology') ||
              lower.includes('substantive fraud signals');

            if (!isExplanatoryNegation) {
              violations.push({
                file: path.relative(srcDir, filePath),
                line: index + 1,
                word,
                text: line.trim(),
              });
            }
          }
        }
      });
    }

    if (violations.length > 0) {
      console.error('Safety violations found:', violations);
    }
    expect(violations).toEqual([]);
  });
});
