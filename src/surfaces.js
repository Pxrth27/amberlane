// name: [texture, tint, roughness, metalness, normal strength]. Same list as MATS in blender/kit.py
export const T = {
  terracotta: ['clay', '#8f7261', .86, 0, .8], beige: ['stucco', '#f1ebe0', .94, 0, .9], bronze: ['flamed', '#77706a', .82, 0, .8], frame: [0, '#2a2725', .42, .5], groove: [0, '#3b2a22', .95, 0],
  teakpanel: ['teakpanel', '#ffffff', .62, 0, .9], steel: [0, '#c3c1bc', .28, 1], chrome: [0, '#d8dadb', .09, 1], louver: [0, '#8b7f72', .5, .3], sill: ['flamed', '#d8d2c8', .7, 0, .4],
  white: ['paint', '#efebe3', .88, 0, .6], accent: ['paint', '#b5a693', .88, 0, .6], cap: [0, '#e3dccf', .9, 0], slab: ['concrete', '#e4dfd6', .9, 0, .6], lacq: ['paint', '#e2dbcf', .42, 0, .08], lacq2: ['paint', '#8b8c7d', .42, 0, .08],
  skirt: ['paint', '#f3efe7', .6, 0, .2], ceil: ['paint', '#f6f3ed', .95, 0, .5], cove: [0, '#ffe2b8', .8, 0],
  vitrified: ['vitrified', '#ffffff', .30, 0, 1], floorwood: ['floorwood', '#ffffff', .5, 0, 1], bathtile: ['bathtile', '#ffffff', .38, 0, 1], bathfloor: ['bathfloor', '#ffffff', .55, 0, 1], splash: ['splash', '#ffffff', .2, 0, 1], marble: ['marble', '#ffffff', .2, 0, 0],
  deck: ['deck', '#ffffff', .68, 0, 1], oak: ['oak', '#ffffff', .5, 0, 1], walnut: ['walnut', '#ffffff', .46, 0, 1], granite: ['granite', '#ffffff', .2, 0, .5], counter: ['marble', '#f4f1eb', .25, 0, 0], ceramic: [0, '#f8f7f3', .1, 0],
  fabric: ['fabric', '#d9cfbf', .97, 0, 1], linen: ['linen', '#f6f2ea', .96, 0, 1], throw: ['fabric', '#a3654a', .97, 0, 1], sage: ['linen', '#8a917a', .97, 0, 1], headb: ['fabric', '#b6a893', .97, 0, 1],
  rug: ['rug', '#ffffff', 1, 0, 1], black: [0, '#1b1a19', .4, .2], screen: [0, '#08090a', .08, 0], brass: [0, '#d3b078', .27, 1], plate: [0, '#f3f1ec', .35, 0], mirror: [0, '#eef0f0', .03, 1], lamp: ['linen', '#fff0d6', .85, 0, .6],
  art: ['art', '#ffffff', .9, 0, 1], art2: ['art2', '#ffffff', .9, 0, 1], curtain: ['linen', '#e6ddcd', .97, 0, 1], paper: [0, '#f1ece0', .95, 0], fruit: [0, '#c8742c', .5, 0],
  navy: [0, '#33485a', 0.5, 0], mustard: [0, '#cf9c45', 0.5, 0], blush: [0, '#d7a08e', 0.5, 0], teal: [0, '#5c857d', 0.5, 0], brick: [0, '#a9503c', 0.5, 0], cream: [0, '#efe5d2', 0.5, 0], crust: [0, '#c08a4e', 0.75, 0], leather: [0, '#7a4b30', 0.42, 0],
  leaf: [0, '#4d6b34', .55, 0], leaf2: [0, '#6c8a48', .55, 0], flower: [0, '#d98fb0', .7, 0], foliage: ['sprig', '#ffffff', .8, 0], bloom: ['sprig2', '#ffffff', .8, 0], shade: [0, '#3f3a36', 1, 0], soil: [0, '#4a3a2c', 1, 0], bark: [0, '#6a5a4a', .95, 0],
  pot: ['concrete', '#d6c8b4', .8, 0, .8], terrazzo: ['terrazzo', '#ffffff', .42, 0, 0], lawn: ['grass', '#ffffff', 1, 0, 1],
  asphalt: ['asphalt', '#ffffff', .95, 0, .8], pavers: ['pavers', '#ffffff', .9, 0, .9], kerb: ['concrete', '#d5d0c6', .9, 0, .8], paintline: [0, '#d9d5c8', .85, 0], tactile: [0, '#b08d3e', .85, 0],
  carwhite: [0, '#dcdcd9', .28, .1], carsilver: [0, '#9a9c9d', .3, .5], cardark: [0, '#33373c', .28, .4], carglass: [0, '#14181b', .06, .1], tyre: [0, '#1a1918', .9, 0], tail: [0, '#7d1512', .3, 0],
  city: [0, '#efede8', 1, 0], cityleaf: [0, '#d9d6cd', 1, 0], citydark: [0, '#dedbd4', 1, 0], cityroad: [0, '#dfdcd5', 1, 0], cityground: [0, '#eceae4', 1, 0], cityline: [0, '#f8f6f1', 1, 0], yellow: [0, '#c99a3a', .7, 0], water: [0, '#8fb3bd', .1, 0], lit: [0, '#ffdca8', .8, 0],
}
/** Seen from both sides. */
export const DOUBLE = new Set(['foliage', 'bloom', 'cityleaf', 'leaf', 'leaf2', 'flower', 'curtain', 'lamp', 'bark', 'screen', 'shade'])
