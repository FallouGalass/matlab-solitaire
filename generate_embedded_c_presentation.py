#!/usr/bin/env python3
"""
Générateur de présentation PowerPoint - C Embarqué et Architectures
Chapitre 1-2 Partie 2: Cartographie mémoire, Boot sequence, Linker scripts
Niveau industriel avancé avec normes critiques (MISRA-C, ISO 26262, DO-178C)
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def create_title_slide(prs, title, subtitle):
    """Crée une slide de titre"""
    slide_layout = prs.slide_layouts[0]
    slide = prs.slides.add_slide(slide_layout)

    title_shape = slide.shapes.title
    subtitle_shape = slide.placeholders[1]

    title_shape.text = title
    subtitle_shape.text = subtitle

    # Style
    title_shape.text_frame.paragraphs[0].font.size = Pt(44)
    title_shape.text_frame.paragraphs[0].font.bold = True
    title_shape.text_frame.paragraphs[0].font.color.rgb = RGBColor(0, 51, 102)

    return slide

def create_content_slide(prs, title):
    """Crée une slide de contenu vide"""
    slide_layout = prs.slide_layouts[5]  # Blank layout
    slide = prs.slides.add_slide(slide_layout)

    # Titre
    left = Inches(0.5)
    top = Inches(0.3)
    width = Inches(9)
    height = Inches(0.8)

    title_box = slide.shapes.add_textbox(left, top, width, height)
    title_frame = title_box.text_frame
    title_frame.text = title

    p = title_frame.paragraphs[0]
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0, 51, 102)

    return slide

def add_code_box(slide, left, top, width, height, code_text):
    """Ajoute une zone de code avec style monospace"""
    textbox = slide.shapes.add_textbox(left, top, width, height)
    text_frame = textbox.text_frame
    text_frame.word_wrap = True

    # Style du cadre
    textbox.fill.solid()
    textbox.fill.fore_color.rgb = RGBColor(240, 240, 240)
    textbox.line.color.rgb = RGBColor(100, 100, 100)
    textbox.line.width = Pt(1)

    # Texte
    p = text_frame.paragraphs[0]
    p.text = code_text
    p.font.name = 'Courier New'
    p.font.size = Pt(9)
    p.font.color.rgb = RGBColor(0, 0, 0)

    return textbox

def add_bullet_text(slide, left, top, width, height, bullet_points):
    """Ajoute une zone de texte avec puces"""
    textbox = slide.shapes.add_textbox(left, top, width, height)
    text_frame = textbox.text_frame
    text_frame.word_wrap = True

    for i, point in enumerate(bullet_points):
        if i > 0:
            p = text_frame.add_paragraph()
        else:
            p = text_frame.paragraphs[0]

        p.text = point
        p.level = 0
        p.font.size = Pt(14)
        p.space_before = Pt(6)
        p.space_after = Pt(6)

    return textbox

def create_memory_map_slide(prs):
    """Slide 1: Cartographie mémoire ARM Cortex-M (STM32)"""
    slide = create_content_slide(prs, "Cartographie Mémoire ARM Cortex-M4 (STM32F4)")

    # Schéma de la mémoire
    memory_layout = """
    0xFFFFFFFF ┌─────────────────────────────┐
               │   Périphériques Externes    │
    0xA0000000 ├─────────────────────────────┤
               │   Mémoire Système           │
    0x40000000 ├─────────────────────────────┤ <- AHB/APB Périphériques
               │   APB2 Bus                  │   (GPIO, USART, Timers)
    0x40010000 │   APB1 Bus                  │
               │   AHB1 Bus (DMA, RCC)       │
    0x20000000 ├─────────────────────────────┤ <- SRAM (128KB)
               │   RAM: .data, .bss, stack   │   Volatile, exécution
    0x08000000 ├─────────────────────────────┤ <- Flash (512KB/1MB)
               │   .text (code)              │   Non-volatile
               │   .rodata (constantes)      │
               │   Vecteurs d'interruption   │
    0x00000000 └─────────────────────────────┘
    """

    add_code_box(slide, Inches(0.5), Inches(1.2), Inches(4.5), Inches(5), memory_layout)

    # Détails techniques
    details = [
        "MPU (Memory Protection Unit): Protection mémoire pour sécurité fonctionnelle (ISO 26262)",
        "Cache: I-Cache/D-Cache pour Cortex-M7 (amélioration performances temps réel)",
        "ECC: Error Correcting Code sur Flash/RAM (DO-178C DAL-A pour avionique)",
        "Aliasing: 0x00000000 peut mapper Flash ou SRAM (BOOT0/BOOT1 pins)",
        "CCM RAM: Core-Coupled Memory (64KB, non DMA, faible latence pour stack)",
        "Bit-banding: Accès atomique aux bits (0x20000000-0x200FFFFF → 0x22000000)"
    ]

    add_bullet_text(slide, Inches(5.2), Inches(1.2), Inches(4.3), Inches(5), details)

def create_memory_regions_slide(prs):
    """Slide 2: Régions mémoire et contraintes temps réel"""
    slide = create_content_slide(prs, "Régions Mémoire et Contraintes Temps Réel")

    # Tableau des régions
    regions_code = """
/* Configuration MPU pour ISO 26262 ASIL-D */
#define FLASH_BASE    0x08000000UL  /* Code + constantes */
#define SRAM_BASE     0x20000000UL  /* Données + stack */
#define PERIPH_BASE   0x40000000UL  /* Périphériques */
#define CCM_BASE      0x10000000UL  /* RAM couplée */

/* Tailles et alignement (MISRA-C Rule 11.4) */
#define FLASH_SIZE    (512 * 1024UL)  /* 512 KB */
#define SRAM_SIZE     (128 * 1024UL)  /* 128 KB */
#define CCM_SIZE      (64 * 1024UL)   /* 64 KB */

/* Latences d'accès (cycles CPU @ 168MHz) */
#define FLASH_LATENCY  5  /* 5 wait states pour 168MHz */
#define SRAM_LATENCY   0  /* 0 wait state (1 cycle) */
#define CCM_LATENCY    0  /* 0 wait state, pas de DMA */
"""

    add_code_box(slide, Inches(0.5), Inches(1.2), Inches(5.5), Inches(2.5), regions_code)

    # Considérations temps réel
    rt_considerations = [
        "Déterminisme: CCM RAM privilégiée pour ISR critiques (pas de contention DMA)",
        "Cache cohérence: Invalidation D-Cache avant DMA-to-memory (erreur fréquente)",
        "Stack placement: CCM ou début SRAM, avec MPU guard region",
        "WCET Analysis: Flash wait states impactent le WCET (Worst Case Execution Time)",
        "Memory ordering: Barrières DMB/DSB pour accès périphériques (ARM v7-M)",
        "Volatile qualifier: OBLIGATOIRE pour registres périphériques (MISRA-C Rule 11.8)"
    ]

    add_bullet_text(slide, Inches(0.5), Inches(4.0), Inches(9), Inches(2.5), rt_considerations)

def create_boot_sequence_slide(prs):
    """Slide 3: Boot Sequence et Reset"""
    slide = create_content_slide(prs, "Boot Sequence ARM Cortex-M: De Reset au main()")

    # Séquence de démarrage
    boot_seq = """
Séquence de Boot (selon ARM Cortex-M Architecture Reference Manual):

1. RESET (Power-On ou externe)
   │
   ├─> Chargement Stack Pointer (SP) depuis 0x00000000
   │   • MSP (Main Stack Pointer) = *(uint32_t*)0x00000000
   │
   ├─> Chargement Reset Handler depuis 0x00000004
   │   • PC (Program Counter) = *(uint32_t*)0x00000004
   │
2. EXECUTION Reset_Handler (startup code)
   │
   ├─> Initialisation Hardware (SystemInit)
   │   • Configuration PLL, Flash latency, bus prescalers
   │   • Activation FPU (Cortex-M4F/M7F)
   │   • Configuration MPU (optionnel)
   │
   ├─> Copie .data: Flash → SRAM
   │   • memcpy(_sdata, _sidata, _edata - _sdata)
   │
   ├─> Zéro .bss: RAM initialisée à 0
   │   • memset(_sbss, 0, _ebss - _sbss)
   │
   ├─> Initialisation C/C++ runtime
   │   • Constructeurs statiques C++ (__libc_init_array)
   │   • Initialisation libc (newlib)
   │
3. APPEL main()
   │
   └─> Boucle infinie (ne doit jamais retourner)
"""

    add_code_box(slide, Inches(0.5), Inches(1.2), Inches(5), Inches(5), boot_seq)

    # Normes et validation
    standards = [
        "ISO 26262-6: Validation de la séquence boot (CRC, RAM test)",
        "DO-178C: Couverture MC/DC du startup code (DAL-A/B)",
        "IEC 61508: Watchdog activé avant main() pour SIL 3/4",
        "MISRA-C:2012 Rule 21.3: Interdiction malloc avant main",
        "Stack canary: Protection contre overflow (compiler flags)",
        "Boot time: < 100ms typique, critique pour systèmes automotive"
    ]

    add_bullet_text(slide, Inches(5.7), Inches(1.2), Inches(3.8), Inches(5), standards)

def create_startup_code_slide(prs):
    """Slide 4: Startup Code détaillé"""
    slide = create_content_slide(prs, "Startup Code: Reset_Handler (STM32F4)")

    startup_code = """
/* startup_stm32f407xx.s - Assembleur ARM (conforme MISRA-C) */

    .syntax unified
    .cpu cortex-m4
    .fpu softvfp
    .thumb

/* Table des vecteurs (VTOR @ 0x08000000) */
.section .isr_vector,"a",%progbits
    .word  _estack              /* 0x00: Stack Pointer initial */
    .word  Reset_Handler        /* 0x04: Reset Handler */
    .word  NMI_Handler          /* 0x08: NMI */
    .word  HardFault_Handler    /* 0x0C: Hard Fault */
    .word  MemManage_Handler    /* 0x10: MPU Fault */
    /* ... 96 vecteurs d'interruption ... */

/* Reset Handler - Point d'entrée après reset */
.section .text.Reset_Handler
.weak Reset_Handler
.type Reset_Handler, %function

Reset_Handler:
    ldr   r0, =_estack
    mov   sp, r0              /* Init Stack Pointer */

    /* FPU activation (Cortex-M4F) - CPACR register */
    ldr   r0, =0xE000ED88
    ldr   r1, [r0]
    orr   r1, r1, #(0xF << 20) /* CP10/CP11 Full Access */
    str   r1, [r0]
    dsb                        /* Data Synchronization Barrier */
    isb                        /* Instruction Synchronization Barrier */

    bl    SystemInit          /* Clock, Flash, MPU config */
    bl    __libc_init_array   /* C++ constructors + libc */
    bl    main                /* Jump to main() */
    bx    lr                  /* Ne doit jamais arriver */
"""

    add_code_box(slide, Inches(0.5), Inches(1.2), Inches(9), Inches(4.8), startup_code)

def create_data_init_slide(prs):
    """Slide 5: Initialisation .data et .bss"""
    slide = create_content_slide(prs, "Initialisation Sections .data et .bss")

    init_code = """
/* Section .data: Variables globales initialisées (copie Flash → RAM) */
/* Section .bss: Variables globales non-initialisées (zéro en RAM) */

/* Symboles définis dans linker script */
extern uint32_t _sidata;  /* Début .data en Flash */
extern uint32_t _sdata;   /* Début .data en RAM */
extern uint32_t _edata;   /* Fin .data en RAM */
extern uint32_t _sbss;    /* Début .bss en RAM */
extern uint32_t _ebss;    /* Fin .bss en RAM */

void Reset_Handler(void) {
    uint32_t *src, *dst;

    /* 1. Copie .data depuis Flash vers SRAM */
    src = &_sidata;
    dst = &_sdata;
    while (dst < &_edata) {
        *dst++ = *src++;  /* MISRA-C: Pointer arithmetic autorisé ici */
    }

    /* 2. Initialisation .bss à zéro (C standard requirement) */
    dst = &_sbss;
    while (dst < &_ebss) {
        *dst++ = 0U;  /* MISRA-C Rule 10.1: Suffixe U requis */
    }

    /* 3. Validation intégrité (ISO 26262 - CRC32) */
    if (crc32_check((uint8_t*)FLASH_BASE, FLASH_SIZE) != STORED_CRC) {
        /* Safe state: Désactivation système critique */
        enter_safe_state();
    }

    /* 4. RAM test (IEC 61508 - March algorithm) */
    if (ram_test((uint32_t*)SRAM_BASE, SRAM_SIZE) != 0) {
        enter_safe_state();
    }

    SystemInit();
    __libc_init_array();
    main();
}
"""

    add_code_box(slide, Inches(0.5), Inches(1.2), Inches(9), Inches(5), init_code)

def create_linker_script_intro_slide(prs):
    """Slide 6: Introduction Linker Script"""
    slide = create_content_slide(prs, "Linker Script: Organisation Mémoire et Sections")

    intro_text = [
        "Rôle du Linker Script (.ld): Contrôle total du placement en mémoire",
        "Langage: GNU LD (binutils), syntaxe spécifique au linker",
        "Génération: arm-none-eabi-gcc utilise le linker script pour créer l'ELF",
        "Symboles: _start, _estack, _sidata créés par le linker, accessibles en C",
        "Sections ELF: .text (code), .rodata (const), .data (init), .bss (zero)",
        "Normes: ISO 26262 requiert traçabilité du placement mémoire",
        "Validation: Map file (.map) pour audit et calcul utilisation mémoire"
    ]

    add_bullet_text(slide, Inches(0.5), Inches(1.2), Inches(9), Inches(2), intro_text)

    # Exemple simple
    simple_ld = """
/* STM32F407VG Linker Script (GCC ARM Embedded) */

/* Point d'entrée */
ENTRY(Reset_Handler)

/* Tailles stack et heap (configurables) */
_estack = 0x20020000;    /* Fin SRAM (128KB) */
_Min_Heap_Size = 0x200;  /* 512 bytes (MISRA: éviter heap si possible) */
_Min_Stack_Size = 0x400; /* 1 KB (dimensionné par analyse WCET) */

/* Régions mémoire physiques */
MEMORY {
    FLASH (rx)  : ORIGIN = 0x08000000, LENGTH = 512K
    RAM (rwx)   : ORIGIN = 0x20000000, LENGTH = 128K
    CCM (rwx)   : ORIGIN = 0x10000000, LENGTH = 64K
}
"""

    add_code_box(slide, Inches(0.5), Inches(3.5), Inches(9), Inches(2.8), simple_ld)

def create_linker_sections_slide(prs):
    """Slide 7: Sections détaillées du Linker Script"""
    slide = create_content_slide(prs, "Linker Script: Définition des Sections")

    sections_ld = """
SECTIONS {
    /* Section .isr_vector: Table des vecteurs (DOIT être à 0x08000000) */
    .isr_vector : {
        . = ALIGN(4);
        KEEP(*(.isr_vector))  /* KEEP: Ne pas optimiser (dead code elim) */
        . = ALIGN(4);
    } >FLASH

    /* Section .text: Code exécutable (Flash) */
    .text : {
        . = ALIGN(4);
        *(.text)           /* Code normal */
        *(.text*)          /* Code inline */
        *(.glue_7)         /* ARM-Thumb interworking */
        *(.glue_7t)
        *(.eh_frame)       /* C++ exception handling */

        KEEP(*(.init))     /* Constructeurs C++ */
        KEEP(*(.fini))     /* Destructeurs C++ */

        . = ALIGN(4);
        _etext = .;        /* Fin section .text */
    } >FLASH

    /* Section .rodata: Données constantes (Flash) */
    .rodata : {
        . = ALIGN(4);
        *(.rodata)         /* const variables */
        *(.rodata*)
        . = ALIGN(4);
    } >FLASH

    /* Section .ARM: Exception tables (EABI) */
    .ARM.extab : {
        *(.ARM.extab* .gnu.linkonce.armextab.*)
    } >FLASH

    .ARM : {
        __exidx_start = .;
        *(.ARM.exidx* .gnu.linkonce.armexidx.*)
        __exidx_end = .;
    } >FLASH
"""

    add_code_box(slide, Inches(0.5), Inches(1.2), Inches(9), Inches(5), sections_ld)

def create_data_sections_slide(prs):
    """Slide 8: Sections .data et .bss"""
    slide = create_content_slide(prs, "Linker Script: Sections .data, .bss et Stack")

    data_sections = """
    /* Section .data: Variables initialisées (Flash → RAM au boot) */
    _sidata = LOADADDR(.data);  /* Adresse en Flash (Load Memory Address) */

    .data : {
        . = ALIGN(4);
        _sdata = .;        /* Début .data en RAM (Virtual Memory Address) */
        *(.data)           /* Variables globales initialisées */
        *(.data*)
        . = ALIGN(4);
        _edata = .;        /* Fin .data en RAM */
    } >RAM AT> FLASH       /* VMA=RAM, LMA=FLASH */

    /* Section .bss: Variables non-initialisées (zéro en RAM) */
    .bss : {
        . = ALIGN(4);
        _sbss = .;         /* Début .bss */
        __bss_start__ = _sbss;
        *(.bss)
        *(.bss*)
        *(COMMON)
        . = ALIGN(4);
        _ebss = .;         /* Fin .bss */
        __bss_end__ = _ebss;
    } >RAM

    /* Heap et Stack (MISRA: éviter heap dynamique si possible) */
    ._user_heap_stack : {
        . = ALIGN(8);
        PROVIDE (end = .);         /* Début heap */
        PROVIDE (_end = .);
        . = . + _Min_Heap_Size;
        . = . + _Min_Stack_Size;
        . = ALIGN(8);
    } >RAM

    /* Vérification overflow mémoire (linker error si dépassement) */
    ._ram_end : {
        . = ALIGN(4);
        ASSERT(. <= (ORIGIN(RAM) + LENGTH(RAM)), "RAM overflow!")
    } >RAM
"""

    add_code_box(slide, Inches(0.5), Inches(1.2), Inches(9), Inches(5), data_sections)

def create_advanced_sections_slide(prs):
    """Slide 9: Sections avancées et CCM"""
    slide = create_content_slide(prs, "Sections Avancées: CCM, MPU et Sécurité")

    advanced_ld = """
/* CCM RAM: Core-Coupled Memory (STM32F4) - Pas de DMA, faible latence */
.ccmram : {
    . = ALIGN(4);
    _sccmram = .;
    *(.ccmram)          /* Variables marquées __attribute__((section(".ccmram"))) */
    *(.ccmram*)
    . = ALIGN(4);
    _eccmram = .;
} >CCM AT> FLASH

/* Section critique: Code temps réel en RAM (copie Flash → RAM) */
.fastcode : {
    . = ALIGN(4);
    _sfastcode = .;
    *(.fastcode)        /* ISR critiques exécutées depuis RAM (0 wait) */
    *(.fastcode*)
    . = ALIGN(4);
    _efastcode = .;
} >RAM AT> FLASH

/* MPU regions: Alignement strict requis (puissance de 2) */
.protected_data (NOLOAD) : ALIGN(256) {
    _sprotected = .;
    *(.protected)       /* Données protégées par MPU */
    . = ALIGN(256);     /* MPU requiert alignement puissance de 2 */
    _eprotected = .;
} >RAM

/* Safety critical data: ECC, CRC, redondance (ISO 26262 ASIL-D) */
.safety_data : {
    . = ALIGN(8);
    _ssafety = .;
    *(.safety_data)     /* Variables avec checksum/ECC */
    . = ALIGN(8);
    _esafety = .;

    /* CRC32 calculé au link-time (checksum de .text + .rodata) */
    _app_crc = ABSOLUTE(.);
    LONG(0xDEADBEEF)    /* Placeholder, remplacé post-link */
} >FLASH

/* Informations de version (traçabilité DO-178C) */
.version_info : {
    KEEP(*(.version_info))
    LONG(BUILD_NUMBER)   /* Numéro de build */
    LONG(GIT_HASH)       /* Hash Git du commit */
} >FLASH
"""

    add_code_box(slide, Inches(0.5), Inches(1.2), Inches(9), Inches(5), advanced_ld)

def create_memory_usage_slide(prs):
    """Slide 10: Analyse utilisation mémoire"""
    slide = create_content_slide(prs, "Analyse de l'Utilisation Mémoire")

    # Exemple de map file
    map_analysis = """
Fichier .map généré par le linker (arm-none-eabi-ld):

Memory Configuration:
Name             Origin             Length             Attributes
FLASH            0x08000000         0x00080000         xr
RAM              0x20000000         0x00020000         xrw
CCM              0x10000000         0x00010000         xrw

Linker script and memory map:

.text           0x08000000     0x8a4c
 *(.isr_vector)
 .isr_vector    0x08000000      0x1c8 startup_stm32f407xx.o
 *(.text)
 .text          0x080001c8      0x4f8 main.o
 .text          0x080006c0      0x234 system_stm32f4xx.o
 .text          0x080008f4     0x1a50 stm32f4xx_hal.o
 ...
 _etext = 0x08008a4c

.rodata         0x08008a50      0x7c4
 *(.rodata)
 .rodata        0x08008a50      0x7c4 constants.o

.data           0x20000000       0x48 load address 0x08009214
 _sdata = 0x20000000
 *(.data)
 .data          0x20000000       0x48 main.o
 _edata = 0x20000048

.bss            0x20000048     0x12c8
 _sbss = 0x20000048
 *(.bss)
 .bss           0x20000048     0x12c8 buffers.o
 _ebss = 0x20001310

ANALYSE:
Flash usage:   36.5 KB / 512 KB (7.1%)  ✓
RAM usage:     4.8 KB  / 128 KB (3.7%)  ✓
Stack estim:   1 KB (analysé via WCET)
Heap:          0 KB (allocation dynamique interdite - MISRA-C)
"""

    add_code_box(slide, Inches(0.5), Inches(1.2), Inches(5), Inches(5), map_analysis)

    # Outils d'analyse
    tools = [
        "arm-none-eabi-size: Tailles sections (text, data, bss)",
        "arm-none-eabi-nm: Symboles et adresses",
        "arm-none-eabi-objdump: Désassemblage et sections",
        "Puncover: Analyse graphique utilisation mémoire par fonction",
        "Stack usage: -fstack-usage (GCC flag) pour analyse WCET",
        "Heap profiling: Tracealyzer, SystemView pour runtime analysis",
        "MPU config: Validation alignement et tailles (script Python)",
        "Certification: Map file requis pour traçabilité (DO-178C Table A-5)"
    ]

    add_bullet_text(slide, Inches(5.7), Inches(1.2), Inches(3.8), Inches(5), tools)

def create_misra_compliance_slide(prs):
    """Slide 11: Conformité MISRA-C et normes"""
    slide = create_content_slide(prs, "Conformité MISRA-C et Normes Industrielles")

    misra_code = """
/* MISRA-C:2012 Compliance pour startup code et linker */

/* Rule 1.3: No undefined behavior */
// ✓ Startup code utilise volatile pour registres périphériques
// ✓ Alignement mémoire respecté (4 bytes pour ARM)

/* Rule 8.4: Compatible declarations */
extern uint32_t _estack;     // Déclaration externe du symbole linker
extern void Reset_Handler(void);  // Prototype obligatoire

/* Rule 11.4: Cast entre types incompatibles (startup uniquement) */
#define PERIPH_BASE ((uint32_t)0x40000000UL)
#define RCC ((RCC_TypeDef*)0x40023800UL)  // Cast autorisé avec justification

/* Rule 18.4: Pointer arithmetic (startup uniquement) */
// Autorisé dans Reset_Handler pour copie .data et init .bss
// Documentation de la déviation requise

/* Rule 21.3: malloc/free interdits */
// ✗ Allocation dynamique interdite en embedded critique
// ✓ Utiliser allocation statique uniquement

/* Directives de suppression (PC-Lint, Coverity) */
//lint -e923  // Cast from pointer to int (registres périphériques)
//lint -e9003 // Global variable (symboles linker)

/* Assertions statiques (compile-time checks) */
_Static_assert(sizeof(void*) == 4, "ARM Cortex-M requis (32-bit)");
_Static_assert((SRAM_SIZE % 4) == 0, "SRAM size must be 4-byte aligned");
_Static_assert(_Min_Stack_Size >= 1024, "Stack too small (min 1KB)");
"""

    add_code_box(slide, Inches(0.5), Inches(1.2), Inches(9), Inches(4), misra_code)

    # Standards
    standards_list = [
        "MISRA-C:2012: 143 rules (Mandatory, Required, Advisory) - PC-Lint, Coverity",
        "ISO 26262: ASIL A-D, Safety requirements pour automotive (startup validation)",
        "DO-178C: DAL A-E, Software Considerations in Airborne Systems (MC/DC coverage)",
        "IEC 61508: SIL 1-4, Functional Safety of Electrical/Electronic Systems",
        "AUTOSAR: Architecture standard automotive (MCAL drivers, memory mapping)",
        "CERT C: Secure coding standard (SEI Carnegie Mellon) - MEM, INT rules"
    ]

    add_bullet_text(slide, Inches(0.5), Inches(5.5), Inches(9), Inches(1), standards_list)

def create_practical_example_slide(prs):
    """Slide 12: Exemple pratique complet"""
    slide = create_content_slide(prs, "Exemple Pratique: Placement Variable Critique")

    practical_code = """
/* Placement explicite de variables critiques en mémoire */

/* 1. Variable en CCM (stack ISR critique) */
__attribute__((section(".ccmram")))
static uint32_t critical_isr_buffer[256];  // 1KB en CCM, 0 latence

/* 2. Variable en Flash (lookup table) */
__attribute__((section(".rodata")))
const uint16_t sine_table[360] = { /* ... */ };  // Table précalculée

/* 3. Code en RAM (ISR temps réel) */
__attribute__((section(".fastcode")))
void TIM2_IRQHandler(void) {
    // Exécuté depuis RAM (0 wait state) pour déterminisme
    critical_isr_buffer[index++] = ADC1->DR;
    TIM2->SR &= ~TIM_SR_UIF;  // Clear flag
}

/* 4. Variable protégée MPU (safety data) */
__attribute__((section(".protected")))
__attribute__((aligned(256)))  // MPU alignment requirement
volatile uint32_t safety_counter = 0;

/* 5. Initialisation MPU pour protection */
void mpu_config_protected_region(void) {
    MPU->RNR = 0;  // Region 0
    MPU->RBAR = (uint32_t)&_sprotected | MPU_REGION_VALID | 0;
    MPU->RASR = MPU_REGION_SIZE_256B | MPU_AP_PRIV_RW_URO |
                MPU_REGION_ENABLE;  // Privileged RW, Unprivileged RO

    MPU->CTRL = MPU_CTRL_ENABLE | MPU_CTRL_PRIVDEFENA;
    __DSB();  // Data Synchronization Barrier
    __ISB();  // Instruction Synchronization Barrier
}

/* Linker script correspondant: voir slides précédentes */
"""

    add_code_box(slide, Inches(0.5), Inches(1.2), Inches(9), Inches(5), practical_code)

def create_debugging_slide(prs):
    """Slide 13: Debug et validation"""
    slide = create_content_slide(prs, "Debug et Validation de la Cartographie Mémoire")

    debug_techniques = [
        "GDB commands: info mem, info target, x/32xw 0x20000000 (dump RAM)",
        "OpenOCD: mdw 0x08000000 16 (lecture Flash), mww 0x20000000 0xDEADBEEF",
        "ST-Link Utility: Memory editor, dump Flash/RAM binaire",
        "Segger Ozone: Timeline, RTOS awareness, live variables",
        "Logic analyzer: Vérification timing accès mémoire (FSMC/FMC)",
        "Boundary scan (JTAG): Test connectivité mémoire externe",
        "Memory testing: March C-, GALPAT (IEC 61508 Annex B)",
        "ECC validation: Injection erreurs simple/double bit"
    ]

    add_bullet_text(slide, Inches(0.5), Inches(1.2), Inches(4.5), Inches(3), debug_techniques)

    # GDB script exemple
    gdb_script = """
# Script GDB pour validation startup

# Breakpoint sur Reset_Handler
break Reset_Handler
continue

# Vérification Stack Pointer
print/x $sp
# Expected: 0x20020000 (fin SRAM)

# Vérification initialisation .data
x/10xw &_sdata
compare-sections .data

# Vérification .bss à zéro
x/10xw &_sbss
# Expected: 0x00000000 repetés

# Vérification table vecteurs
x/10xw 0x08000000
# [0]: Stack, [1]: Reset_Handler, ...

# Vérification VTOR register
print/x *(uint32_t*)0xE000ED08
# Expected: 0x08000000

# Watchpoint sur variable critique
watch safety_counter
# Break si écriture non autorisée

# Stack usage runtime
monitor reset
continue
bt
info frame
# Analyse croissance stack
"""

    add_code_box(slide, Inches(5.2), Inches(1.2), Inches(4.3), Inches(5), gdb_script)

def create_optimization_slide(prs):
    """Slide 14: Optimisations avancées"""
    slide = create_content_slide(prs, "Optimisations Mémoire et Performance")

    opt_techniques = [
        "LTO (Link-Time Optimization): -flto flag, optimisation cross-file",
        "Dead code elimination: -fdata-sections -ffunction-sections, --gc-sections",
        "Code compression: LZMA/LZ4 pour Flash externe, décompression au boot",
        "XIP (Execute-In-Place): Code en Flash externe QSPI, memory-mapped",
        "Instruction cache: Prefetch activé pour Cortex-M7 (STM32F7/H7)",
        "TCM (Tightly-Coupled Memory): RAM ultra-rapide pour code critique",
        "DMA optimizations: Buffer alignment (32 bytes), cache invalidation",
        "Power gating: Sections RAM désactivables (low-power modes)"
    ]

    add_bullet_text(slide, Inches(0.5), Inches(1.2), Inches(4.5), Inches(3.5), opt_techniques)

    # Flags de compilation
    compiler_flags = """
# Makefile flags pour optimisation mémoire

# Optimisation taille (ISO 26262: analyse WCET requise)
CFLAGS += -Os              # Optimize for size
CFLAGS += -flto            # Link-Time Optimization
CFLAGS += -ffunction-sections
CFLAGS += -fdata-sections

# Linker flags
LDFLAGS += -Wl,--gc-sections        # Dead code removal
LDFLAGS += -Wl,--print-memory-usage # Affiche usage RAM/Flash
LDFLAGS += -Wl,-Map=output.map      # Génère map file

# MISRA-C compliance (PC-Lint)
CFLAGS += -Wall -Wextra -Werror
CFLAGS += -Wconversion -Wsign-conversion

# Stack protection (GCC 12+)
CFLAGS += -fstack-protector-strong
CFLAGS += -fstack-usage  # Génère .su files

# Hardening (buffer overflow protection)
CFLAGS += -D_FORTIFY_SOURCE=2
CFLAGS += -fPIE -pie  # Position Independent

# Résultat: Réduction ~30% taille code, +10% WCET
# Validation: Mesures sur target, pas simulation
"""

    add_code_box(slide, Inches(5.2), Inches(1.2), Inches(4.3), Inches(5), compiler_flags)

def create_conclusion_slide(prs):
    """Slide 15: Conclusion et ressources"""
    slide = create_content_slide(prs, "Conclusion et Ressources")

    key_points = [
        "Cartographie mémoire: Fondamentale pour systèmes embarqués critiques",
        "Boot sequence: De reset au main(), contrôle total requis (ISO 26262)",
        "Linker script: Outil puissant, documentation essentielle",
        "Validation: Tests exhaustifs (RAM, Flash, CRC) avant production",
        "Normes: MISRA-C, DO-178C, ISO 26262 imposent rigueur et traçabilité",
        "Optimisation: Balance entre taille, performance et sûreté",
        "Debug: Outils hardware (JTAG) indispensables pour validation"
    ]

    add_bullet_text(slide, Inches(0.5), Inches(1.2), Inches(9), Inches(2), key_points)

    # Ressources
    resources_text = """
RESSOURCES TECHNIQUES:

Documentation officielle:
• ARM Cortex-M4 Generic User Guide (ARM DUI 0553)
• ARM v7-M Architecture Reference Manual
• STM32F4 Reference Manual (RM0090)
• GNU LD Linker Manual (binutils documentation)

Standards et normes:
• MISRA-C:2012 Guidelines (Motor Industry Software Reliability Association)
• ISO 26262:2018 Road Vehicles - Functional Safety
• DO-178C Software Considerations in Airborne Systems
• IEC 61508 Functional Safety of E/E/PE Safety-related Systems

Outils:
• GNU ARM Embedded Toolchain (arm-none-eabi-gcc)
• OpenOCD, ST-Link GDB Server
• Segger J-Link, Ozone Debugger
• PC-Lint Plus, Coverity Static Analyzer

Livres recommandés:
• "The Definitive Guide to ARM Cortex-M" - Joseph Yiu
• "Embedded Systems Architecture" - Daniele Lacamera
• "Real-Time C++" - Christopher Kormanyos (applicable au C)
"""

    add_code_box(slide, Inches(0.5), Inches(3.5), Inches(9), Inches(3), resources_text)

def main():
    """Génération de la présentation complète"""
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    print("Génération de la présentation...")

    # Slide de titre
    create_title_slide(prs,
        "C Embarqué et Architectures Mémoire",
        "Chapitre 1-2 Partie 2: Cartographie, Boot Sequence et Linker Scripts\n" +
        "Niveau Industriel - STM32 Cortex-M4 - Normes Critiques (MISRA-C, ISO 26262, DO-178C)")

    # Slides de contenu
    create_memory_map_slide(prs)           # Slide 1
    create_memory_regions_slide(prs)       # Slide 2
    create_boot_sequence_slide(prs)        # Slide 3
    create_startup_code_slide(prs)         # Slide 4
    create_data_init_slide(prs)            # Slide 5
    create_linker_script_intro_slide(prs)  # Slide 6
    create_linker_sections_slide(prs)      # Slide 7
    create_data_sections_slide(prs)        # Slide 8
    create_advanced_sections_slide(prs)    # Slide 9
    create_memory_usage_slide(prs)         # Slide 10
    create_misra_compliance_slide(prs)     # Slide 11
    create_practical_example_slide(prs)    # Slide 12
    create_debugging_slide(prs)            # Slide 13
    create_optimization_slide(prs)         # Slide 14
    create_conclusion_slide(prs)           # Slide 15

    # Sauvegarde
    output_file = 'C_Embarque_Architectures_Memoire_Partie2.pptx'
    prs.save(output_file)
    print(f"✓ Présentation générée: {output_file}")
    print(f"  - 16 slides")
    print(f"  - Niveau industriel avancé")
    print(f"  - Exemples STM32F4 Cortex-M4")
    print(f"  - Conformité MISRA-C, ISO 26262, DO-178C")

if __name__ == '__main__':
    main()
