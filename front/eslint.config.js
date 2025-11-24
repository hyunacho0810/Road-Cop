import js from '@eslint/js'
import globals from 'globals'
import reactHooks from 'eslint-plugin-react-hooks' 
import reactRefresh from 'eslint-plugin-react-refresh'
import tseslint from 'typescript-eslint'
import react from 'eslint-plugin-react'
import jsxA11y from 'eslint-plugin-jsx-a11y'
import importPlugin from 'eslint-plugin-import'



export default [
  {
    ignores: ['dist', 'node_modules','*.config.js','*.config.ts'],
  },
  {
    files: ['**/*.{ts,tsx}'],
    ...js.configs.recommended,
    plugins: {
      '@typescript-eslint': tseslint.plugin,
      'react': react,
      'react-hooks': reactHooks,
      'react-refresh': reactRefresh,
      'jsx-a11y': jsxA11y,
      'import': importPlugin,
    },
    languageOptions: {
      ecmaVersion: 2020,
      globals: globals.browser,
      parser: tseslint.parser,
      parserOptions: {
        ecmaFeatures: {
          jsx: true,
        },
      },
    },
    settings: {
      react: {
        version: 'detect',
      },
      'import/resolver': {
        typescript: {
          alwaysTryTypes: true,
        },
        node: true,
      },
    },

    rules:{
      // === React 관련 규칙 ===
      'react/react-in-jsx-scope': 'off',
      'react/prop-types': 'off',
      'react/jsx-uses-react': 'off',
      'react/jsx-uses-vars': 'warn',
      'react/jsx-key': 'error',
      'react/no-array-index-key': 'warn',
      'react/self-closing-comp': 'error',

      // === TypeScript 관련 규칙 ===
      '@typescript-eslint/no-unused-vars': 'warn',
      '@typescript-eslint/no-explicit-any': 'warn', 
      '@typescript-eslint/no-var-requires': 'error',


      // === 접근성 규칙 ===
      'jsx-a11y/alt-text': 'warn',
      'jsx-a11y/aria-props': 'error',
      'jsx-a11y/aria-proptypes': 'error',
      'jsx-a11y/aria-unsupported-elements': 'error',
      'jsx-a11y/role-has-required-aria-props': 'error',
      'jsx-a11y/role-supports-aria-props': 'error',
      
      // === React Hooks 규칙 ===
      'react-hooks/rules-of-hooks': 'error',
      'react-hooks/exhaustive-deps': 'warn',
      
      // === React Refresh 규칙 ===
      'react-refresh/only-export-components': ['warn', { 
        allowConstantExport: true 
      }],
      
      // === 일반 JavaScript 규칙 ===
      // 'no-console': 'warn',
      'no-debugger': 'error',
    }
  },
  // dev.ts 파일 eslint 규칙 예외
  {
    files: ['**/lib/dev.ts'],
    rules: {
      // 'no-console': 'off',
    },
  },
  // shadcn/ui 컴포넌트 eslint 규칙 예외 
  {
    files: ['**/components/ui/**/*.{ts,tsx}'],
    rules: {
      // 'no-console': 'off',
      '@typescript-eslint/no-unused-vars': 'off',
      '@typescript-eslint/no-explicit-any': 'off',
      'react/prop-types': 'off',
      'react/jsx-key': 'off',
      'react/self-closing-comp': 'off',
      'react-refresh/only-export-components': 'off',
    },
  },
]


