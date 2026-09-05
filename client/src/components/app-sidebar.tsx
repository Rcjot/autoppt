"use client";

import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarHeader,
  SidebarMenu,
  SidebarMenuItem,
  SidebarRail,
  SidebarMenuButton,
} from "@/components/ui/sidebar";

import Link from "next/link";
import { Users, Sparkles, Heart } from "lucide-react";
import { useSidebar } from "@/components/ui/sidebar";
import { usePathname } from "next/navigation";

export function AppSidebar() {
  const { state } = useSidebar();
  const pathname = usePathname();

  const isHomeActive = pathname === "/";
  const isMembersActive = pathname.startsWith("/members");
  const isMarriagesActive = pathname.startsWith("/marriages");
  const isPptActive = pathname === "/";

  return (
    <Sidebar collapsible="icon">
      <SidebarHeader>
        <Link
          href="/"
          className={`flex items-center gap-2 ${state != "expanded" ? "pl-1.5" : "px-2"} ${
            isHomeActive ? "text-primary" : ""
          }`}
        >
          <Sparkles className="h-5 w-5" />
          {state === "expanded" && (
            <span className="font-semibold text-lg">AutoPpt</span>
          )}
        </Link>
      </SidebarHeader>

      <SidebarContent className="p-2">
        <SidebarMenu>
          <SidebarMenuItem>
            <SidebarMenuButton asChild isActive={isMembersActive}>
              <Link href="/members">
                <Users />
                {state === "expanded" ? (
                  <span>Members</span>
                ) : (
                  <span className="sr-only">Members</span>
                )}
              </Link>
            </SidebarMenuButton>
          </SidebarMenuItem>
          <SidebarMenuItem>
            <SidebarMenuButton asChild isActive={isMarriagesActive}>
              <Link href="/marriages">
                <Heart />
                {state === "expanded" ? (
                  <span>Marriages</span>
                ) : (
                  <span className="sr-only">Marriages</span>
                )}
              </Link>
            </SidebarMenuButton>
          </SidebarMenuItem>
          <SidebarMenuItem>
            <SidebarMenuButton asChild isActive={isPptActive}>
              <Link href="/">
                <Sparkles />
                {state === "expanded" ? (
                  <span>PPT Generator</span>
                ) : (
                  <span className="sr-only">PPT Generator</span>
                )}
              </Link>
            </SidebarMenuButton>
          </SidebarMenuItem>
        </SidebarMenu>
      </SidebarContent>

      <SidebarFooter>
        <SidebarMenu>
          <SidebarMenuItem>
            <SidebarMenuButton>
              {state === "expanded" && <span>2026</span>}
            </SidebarMenuButton>
          </SidebarMenuItem>
        </SidebarMenu>
      </SidebarFooter>

      <SidebarRail />
    </Sidebar>
  );
}
