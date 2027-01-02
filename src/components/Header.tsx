'use client';

import { usePathname } from 'next/navigation';
import React, { useState, useEffect } from 'react';
import { navigations } from '@/data/website.config';
import {
  RiMenuLine,
  RiCloseLine,
  RiSunLine,
  RiMoonLine,
} from '@remixicon/react';
import Image from 'next/image';
import Link from 'next/link';
import { Button } from '@/components/ui/button';
import { useTheme } from 'next-themes';

export default function Header() {
  const [menuIsOpen, setMenuIsOpen] = useState(false);
  const [mounted, setMounted] = useState(false);

  const pathname = usePathname();
  useEffect(() => {
    const today = new Date(Date.now() + 8 * 3600000).toISOString().slice(0, 7);
    document.querySelectorAll<HTMLTimeElement>('#teaching time[datetime]').forEach(time => {
      const status = time.querySelector('.scheduled');
      if (status && today >= time.dateTime) status.textContent = '–Present';
    });
  }, [pathname]);

  const { theme, setTheme } = useTheme();

  useEffect(() => {
    setMounted(true);
  }, []);

  if (!mounted) {
    return null;
  }

  const nav = navigations.map((navigation) => (
    <Button asChild variant='ghost' key={navigation.name}>
      <Link href={navigation.route} className=' font-normal'>
        {navigation.name}
      </Link>
    </Button>
  ));

  return (
    <div
      className={`flex flex-col fixed z-10 top-0 w-full bg-neutral-50/80 dark:bg-neutral-800/30 backdrop-blur-lg content-start `}
    >
      <nav className='flex items-center justify-between m-auto md:w-[43rem] w-full py-4 text-lg px-4 h-auto'>
        <Link onClick={() => setMenuIsOpen(false)} href="/" className="inline-flex items-center gap-2 md:gap-3 pl-1 md:pl-2 font-semibold whitespace-nowrap">
          DynInf Lab
          <Image src="/images/dyninf.png" unoptimized alt="" width={80} height={41}
            className="w-16 md:w-20 h-auto dark:invert" />
        </Link>
        <div className='flex'>
          <div className='md:block hidden text-neutral-600 dark:text-neutral-200 '>
            {nav}
          </div>

          <Button
            variant='ghost'
            size='icon'
            aria-label="Toggle navigation" className="md:hidden"
            onClick={() => {
              setMenuIsOpen(!menuIsOpen);
            }}
          >
            {menuIsOpen ? (
              <RiCloseLine className='w-5 h-5' />
            ) : (
              <RiMenuLine className='w-5 h-5' />
            )}
          </Button>

          <Button
            variant='ghost'
            size='icon'
            aria-label="Toggle theme" onClick={() =>
              theme === 'light' ? setTheme('dark') : setTheme('light')
            }
          >
            {theme === 'light' ? (
              <RiSunLine className='w-5 h-5' />
            ) : (
              <RiMoonLine className='w-5 h-5' />
            )}
          </Button>
        </div>
      </nav>

      <div
        className={`h-lvh flex flex-col w-3/4 m-auto mt-8 gap-4 md:hidden ${
          menuIsOpen ? 'block' : ' hidden'
        }`}
        onClick={() => setMenuIsOpen(false)}
      >
        {nav}
      </div>
    </div>
  );
}
